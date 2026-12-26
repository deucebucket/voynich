# Round 106 preregistration: coupling structure, five discriminating tests from Gemini's second look

Written and merged **before any round-106 statistic is computed**. Scripts `scripts106/`, results `results106/`, report `scripts106/REPORT106_COUPLING_STRUCTURE.md`. Deviations found after this file is merged go in the report's "Deviations" section, dated.

No decipherment is claimed and no meanings are assigned. "Entry", "verse", "wrap" and "key" name statistical profiles and generator families, not claims about what the manuscript says.

## Source of the tests

Gemini's second-look review of the dossier (`var/review_in/gemini_second_look_2026-11-22.pdf`, Sections 4, 5 and 8). Section 4 ranks two families as tied on the certified constraints:

- **Rank 1 (tied):** a line-composed slot/table generator with neighbour coupling;
- **Rank 2 (tied):** line-bounded entry or prose text under a structured verbose or syllabic encoding with positional edge rules;

and adds an unbuilt **Rank 3** hybrid (table/slot encoding of a real short-entry source). Section 8 names as open: does the R80/R82 one-edit line coupling reset across paragraph boundaries, and does R84's core-versus-edge split survive within one scribe under other carvings. Section 5 proposes ten tests. This round runs **#6, #4, #7, #3 and #8** as T1-T5, keeping Gemini's predictions, controls, expected effects and falsifiers. Where this file has to make Gemini's wording operational (a statistic, a threshold not given), it says so. Gemini's table cells are quoted where they set a number.

## What is known before this round (no new number has been computed)

- R80 (secondary reading, gate inconclusive): neighbouring lines **within a paragraph** share interior words and one-edit variants beyond the page null (ED1 lag-1 z +12.2, LEX +6.3); line-independent generators are flat; verse controls (Tang, Kiều, Dante) are detected through line-edge rhyme or length period at z 20-106; Voynich has no end-slot period. R80 never scored pairs that **cross** a paragraph break (its pairs are same page and same paragraph). R80's own limits note that layout-broken verse was not tested.
- R82: the coupling is undirected (DIR 0.493).
- R84 (component reading after D1): Currier A vs B is CORE (R 0.18) with single-glyph D74 edges, BOTH (R 1.98) with multi-glyph D74x edges. Hand is not held fixed: herbal A is hand 1, herbal B hands 2, 3, 5.
- R73/R87: line-final room gradient on 798 boxed lines of 90 pages (R22 boxes), mostly herbal A hand 1. R88: line-start words are longer than mid-line ones after length matching (lambda 1.083, fits WRAP and SET+WRAP).
- R91: T3b (paragraph glyph profile vs stratum rest, minus the rank-aligned value; within-page token null) ratio 1.19 on Voynich, matched by Timm (1.22); ISO 1.00. All R91 keyed controls change the key per paragraph.
- R104: Lavinde-type generators (`scripts104/lib104.py`) with one key per text.
- Counts checked while writing this file (structure only, no statistic): 10b `voynich_running` has 4,130 paragraph lines in 742 paragraphs (median 4 lines); 3,388 consecutive same-page line pairs are within a paragraph and 535 cross a paragraph break. Hand x section token counts: hand 1 herbal A 8,029 (95 pages, 24 bifolia), hand 1 pharmaceutical A 2,339 (16 pages, 3 bifolia), hand 3 stars B 10,429 (22 pages, 6 bifolia), hand 3 herbal B 535 (6 pages, 1 bifolium).

## General rules (round 10 house rules)

- Corpus 10b `voynich_running` through `lib10`; controls from `data10` (Bede, Dante, Caesar) and the established control texts named below.
- Every test has a positive control and a negative control, run and read **before** the Voynich number is read. A test whose gate fails is reported as "instrument not certified" and its Voynich number is descriptive only.
- Own-shuffle nulls with at least 30 seeds; reported as mean, sd, z and ratio (or excess). Null sizes per test below.
- CPU only, at most 2 processes, `OMP/MKL/OPENBLAS_NUM_THREADS=2`, `nice -n 10`. Any job expected to run over 30 minutes writes checkpoints and a log that advances.
- Existing round code is imported, not reimplemented: `scripts80/common80.py` (line measures, position-stratified page null), `scripts84/common84.py` (decompositions, divergences, classification), `scripts73/common73.py` (R22 boxes, page capacities, layout engine), `scripts91/common91.py` (T3b, ISO, token null), `scripts104/lib104.py` (Lavinde-type encipherment).

---

## T1 (Gemini #6): paragraph-boundary reset of the R80/R82 one-edit line coupling

**Gemini, verbatim cells:** prediction "Under entry-based text (Rank 2/3), lag-1 interior ED1/LEX coupling drops sharply across paragraph breaks"; positive control "Real entry lists (Culpeper, Herbarium) and prose paragraphs laid on 10b skeleton"; negative control "Page-level random walk / undirected drift simulator ignoring paragraph breaks"; expected effect "Within-par ED1 z minus across-par ED1 z >= +4"; falsified if "Across-paragraph ED1 coupling equals within-paragraph coupling (ratio >= 0.90)"; discriminates "Entry/topic-bounded text (Rank 2/3) vs continuous mechanical drift (Rank 1/4)".

**Pairs.** Consecutive lines n, n+1 on the same page. WITHIN: same paragraph. ACROSS: n is the last line of a paragraph and n+1 the first line of the next paragraph on that page.

**Measures.** R80's ED1 (number of one-edit pairs between the two lines' interior word sets, stoplist of the text's 10 most frequent words) is primary; R80's LEX (shared interior word types) is secondary. Code: `common80.LineFeat`, `common80.pair_scores`.

**Null.** R80's position-stratified line permutation within page (classes first / last / middle / single-line paragraph kept in place), 200 seeds. For each pair type: excess per pair e = mean(obs) - mean(null); z = (obs - null mean) / null sd.

**Statistics.** ratio = e_across / e_within (ED1); dz = z_within - z_across; 95% CI of ratio by page bootstrap (1,000 resamples of pages, per-page observed and null-mean sums).

**Classification per text (operational form of Gemini's cells).**
- RESET: dz >= +4 and ratio <= 0.5 and the bootstrap upper bound of ratio < 0.90.
- NO RESET: ratio >= 0.90 (Gemini's falsifier) and z_within >= 3.
- PARTIAL: anything else with z_within >= 3. NO COUPLING: z_within < 3.

**Texts.**
- Voynich: 10b, R80 line builder (`common80.lines_from_tokens`).
- Positive, own layout: (P1) Culpeper 1653 entries (`data62/culpeper_tokens.json`; one entry per paragraph, 8-word lines, paragraphs packed into pages of >= 20 lines by `common80.pack_pages`); (P2) the German Herbarium with its own lines and paragraphs (`common51.real_text("herbarium_de")`); (P3) R80's `herbal_entries` (round 63 herbals cut to 8-word lines).
- Positive on the 10b skeleton: every Voynich paragraph is filled with the first N words of one source unit, N = the paragraph's word count, keeping the Voynich line lengths; source units shorter than N are skipped, in source order, recycling from the start if exhausted. (P4) Culpeper entries; (P5) round 63 herbal entries (`herball_1552`, `compleat_herbal_1694` "p" units); (P6) prose paragraphs: Pliny's Natural History blank-line paragraphs (raw file of `common51.REAL_TEXTS["pliny_la"]`).
- Negative: (N1) Culpeper entries concatenated into one stream and poured over the 10b skeleton ignoring paragraphs (same words as P4, breaks not aligned with entries); (N2) Bede laid continuously on the skeleton (`common51.control("latin_bede")`, as in R80); (N3) DRIFT, a page-level random-walk generator on the 10b skeleton that ignores paragraph breaks: each interior word, with probability 0.2, copies a random interior word of the previous line on the page (any paragraph) and with probability 0.5 changes one unit of it (insert, delete or substitute, unit drawn from Voynich unit frequencies); otherwise it draws from the Voynich 10b word unigram. Line-edge words are drawn from the Voynich line-initial and line-final word distributions. Seed 1060.
- Reference (no gate): token-shuffled Voynich within page (`common51.control("shuffled")`), Timm (`common51.control("timm")`).

**Gate.** At least 2 of the 3 skeleton positives P4-P6 and at least 2 of the 3 own-layout positives P1-P3 classify RESET; all of N1-N3 classify NO RESET. If the gate fails, the T1 Voynich label is "instrument not certified".

**Voynich verdict.** RESET favours entry/topic-bounded text (Rank 2/3). NO RESET (Gemini's falsifier) favours continuous coupling that ignores paragraph breaks (Rank 1 with a coupling rule, or Rank 4). PARTIAL is reported as such with the ratio and its CI. Sections x Currier cells of >= 50 across pairs are reported descriptively.

## T2 (Gemini #4): within-hand cross-section core vs edge decomposition (R84b)

**Gemini, verbatim cells:** data "Corpus 10b within Hand 1 (Herbal A vs Pharma A) and within Hand 3 (Herbal B vs Stars B), under 1-glyph and 3-glyph (D74x) carvings"; prediction "Core excess >> edge excess holds within a single scribe across both carvings"; positive "Single-scribe multi-topic Latin compendium (Culpeper) + multi-table generator"; negative "Within-section random page split (same hand, same section)"; expected "Core/edge ratio R < 0.5 within Hand 1 and Hand 3 under both carvings"; falsified if "R reverses under D74x or vanishes within Hand 1 / Hand 3"; discriminates "Content/table shift (C8) vs scribe-hand confound + carving artefact (R84)".

**Pairs (X vs Y).** H1: hand 1 herbal A vs hand 1 pharmaceutical A. H3: hand 3 herbal B vs hand 3 stars B. Reference rows (no gate): pooled A vs B and herbal A vs herbal B, rerun on this round's instrument for comparison with R84.

**Carvings.** 1-glyph: R84's D74 (`common84.dec74`: initial ch, dch, q, qo, sh; final g, m, n, r, y). 3-glyph: D74x (`common84.inventory_x` on all 10b A+B words, max 3 units, thresholds 0.70 / 100, then `make_decx`), as in R84.

**Instrument.** R84's component divergences (JS in bits for initial edge I, final edge F, edge configuration IF, core C, word W; `common84.js_vec`) with two changes forced by the cell sizes: (a) the permutation unit is the **page** (hand 3 herbal B is one bifolium; R84 itself used pages for its hand-3 cell); (b) because the two sides differ greatly in size (535 vs 10,429 tokens), each side is **rarefied** to the smaller side's token count before JS (multivariate hypergeometric draw of tokens), for the observed split (mean of 30 rarefactions) and for each of 200 page-label permutations (one rarefaction each). Excess = obs - null mean, z, R = E_IF / E_C. Classification: R84's rule (`common84.classify_component`: a component "differs" if z >= 3 and obs above all null values; EDGE / CORE / BOTH / NONE with R >= 3 / <= 1/3).

**Controls.**
- Negative (Gemini): within-section random page split, same hand: hand 1 herbal A, 16 random pages vs the other 79 (pharma's page count); hand 3 stars B, 6 random pages vs the other 16 (herbal B's page count). 10 split seeds each; expected NONE in >= 8 of 10 per carving.
- Positive, multi-table generator (Gemini): on hand 1 herbal A, a random half of the pages (seed 1062) is rewritten: PC-C respells cores (`common84.plant_core`, 50% of core types) keeping edges, expected CORE; PC-E respells edges keeping cores (D74: `common84.plant_edges`; D74x: the same cyclic map applied to the three most frequent initial and the three most frequent final D74x strings), expected EDGE. Both carvings.
- Positive, single-author multi-topic compendium (Gemini names Culpeper): Culpeper 1653 "simples" vs "compounds" (one author, two topics), page units. Its carvings are the same data-driven inventories run on its letters (`inventory_x` with max 1 and max 3 units, same thresholds). Expected CORE under both. If an inventory comes out empty (edges degenerate), that carving's Culpeper row is reported as uninformative and the multi-table generator carries the gate for it.

**Gate.** Per carving: PC-C CORE, PC-E EDGE, negative splits NONE in >= 8/10 (both hands). Culpeper is expected CORE (gate where informative).

**Voynich verdict (Gemini's thresholds).** "Core holds within hand" if R < 0.5 and core z >= 3 for both H1 and H3 under both carvings. "Falsified" if R > 1 under D74x (reversal) or the core component does not differ (z < 3 or not above all) within H1 or H3. Otherwise "mixed", stated per cell. Family reading: Gemini lists this test as content/table shift vs hand/carving artefact, not as Rank 1 vs Rank 2. A section-specific core shift within one hand fits Rank 3 (section-specific core vocabulary independent of hand) and is also produced by a Rank-1 generator with per-section tables; the report will say which of these the result can and cannot separate.

## T3 (Gemini #7): layout-broken verse positive control for R80

**Gemini, verbatim cells:** data "3 verse corpora (Latin/Italian/Vietnamese) wrapped to Voynich line widths"; prediction "Tests whether R80 end-slot periodicity still detects verse when physical lines do not align with metrical lines"; positive "Unwrapped verse (R80) vs layout-wrapped verse"; negative "Prose (Bede, Pliny) wrapped to identical widths"; expected "If wrapped verse drops to z < 2, R80 verse rejection is blind to layout-broken verse"; falsified if "Wrapped verse stays z > 10".

**Texts.** The R80 verse texts as built by `common80.build_all`: Tang (pinyin), Kiều (Vietnamese), Dante (Italian), hymns (Latin, `data20`). Prose: Bede, Pliny (R80 builds).

**Layouts.**
- U (unwrapped, R80): each text's own verse lines. Re-run with this round's code as the positive reference.
- W1 (Voynich skeleton): the text's words in order poured onto the 10b Voynich line skeleton (page, paragraph and words-per-line of `voynich_running`), until the words run out.
- W2 (width wrap): each poem/stanza/paragraph of the source wrapped greedily at a fixed width in letters, W = Voynich mean line length (units + spaces) x (text mean word length / Voynich mean word length), so mean words per line match Voynich; wrapped paragraphs packed into pages of >= 20 lines (`common80.pack_pages`).

**Instrument.** `common80.analyze` unchanged (six measures, lags 1-10 within paragraph, position-stratified page null, 200 seeds, Holm alpha 0.01 per family). LEN is excluded under W1 (skeleton line lengths, R80 deviation D2) and kept under U and W2.

**Statistic.** maxPer = the largest z over the periodic family (NM, PER_2, PER_3, PER_4 of every measure used). Per text and layout: DETECTED if class LAG-STRUCTURED and maxPer > 10 (Gemini's falsifier level); BLIND if maxPer < 2 (Gemini's level); WEAK otherwise.

**Gate.** Under U, at least 3 of 4 verse texts are LAG-STRUCTURED (R80's G1 reproduced). Prose under W1 and W2 is not LAG-STRUCTURED. If prose comes out LAG-STRUCTURED under a layout, that layout's verse labels are not certified.

**Verdict.** "R80 verse elimination is blind to layout-broken verse" if at least 2 of the 3 verse texts that were DETECTED under U are BLIND under both W1 and W2. "Not blind" (Gemini's falsifier) if at least 2 of them stay DETECTED (maxPer > 10) under both. Otherwise "partially blind", stated per text. There is no Voynich number in T3; the result qualifies R80's verse elimination. Family reading: blindness reopens a layout-broken verse source within Rank 2; detection keeps the R80 elimination.

## T4 (Gemini #3): right-margin room vs next-line first-word length (R88 wrap falsifier)

**Gemini, verbatim cells:** data "R22/R87 line-end ink x-coordinates + corpus 10b next-line-start word lengths"; prediction "Tight right margin on line n predicts a longer first word on line n+1"; positive "Greedy-wrapped Latin/Italian (Herbarium 1485, Della Pittura, WRAP sim)"; negative "Within-page line-order permutation & pure SET"; expected "Positive Spearman rho >= +0.15"; falsified if "rho <= 0 while WRAP/natural texts show rho >= +0.15"; discriminates "True word-wrap layout component vs non-wrap positional line-start grammar (R88)".

**Sign, made operational.** Greedy word wrap moves a word to the next line when it does not fit in the room left; so a line that ends with **more** room left is followed by a **longer** first word. Gemini's wording ("tight right margin ... predicts a longer first word") reads in the opposite direction. This file fixes the statistic as rho = Spearman(room on line n, length of the first word of line n+1), room = distance from the line's end to the page's right text edge (larger = looser), wrap predicting rho > 0; the positive controls fix the sign empirically before Voynich is read. Gemini's thresholds (+0.15, <= 0) are applied to this rho.

**Pairs.** Line n and line n+1 consecutive in the same paragraph on the same page (n is never paragraph-final, n+1 never paragraph-initial).

**Voynich room.**
- Primary (image): R73/R47 boxed lines (`common73.image_recs`, all boxed eligible lines; R22 boxes): room = gap = max(0, E - x1) / w, E = the page's 90th percentile of line-end x, w = the line's glyph width (R47 definition). 90 pages.
- Secondary (text, all pages): room = page 90th percentile of eligible-line length (units + spaces, `rows["tot_raw"]`) minus the line's own length.
- Next first word length = units (10b) of the first token of line n+1.

**Statistic.** rho_w = Spearman correlation of within-page centred ranks (ranks of room and of next length taken within page, centred per page, pooled). Null: next-line lengths permuted among the pairs of the same page, 2,000 seeds (z, one-sided p). Page bootstrap 95% CI (1,000).

**Controls.**
- Positive (WRAP sim): Bede and Dante words greedily wrapped onto the Voynich page capacities (`common73.page_structure`, `common73.wrap`, jitter 1.0, the R73 layout engine), room = nominal capacity minus used length (`common73.measure_layout` gap).
- Positive (natural): the German Herbarium and Della Pittura with their own line breaks (`common51.real_text`; hyphenated breaks as that loader leaves them): room = page 90th percentile of line length (letters + spaces) minus the line's length.
- Negative (pure SET): the Bede WRAP sim with the first word of every non-initial line replaced by a word drawn from that text's line-initial word distribution, room unchanged (seed 1064); and token-shuffled Voynich (within page; image room of the real line kept, first words from the shuffled text).
- Negative (permutation): the within-page null itself.

**Gate.** Both WRAP sims and both natural texts give rho_w >= +0.15 with p < 0.01; the SET control and shuffled Voynich give |z| < 2.5.

**Voynich verdict.** WRAP PRESENT if rho_w >= +0.15 and p < 0.01 (image, primary); FALSIFIED (Gemini) if rho_w <= 0; WEAK if 0 < rho_w < 0.15 with p < 0.01; otherwise NOT SIGNIFICANT. The text measure is secondary and reported alongside. Family reading: a wrap signal supports running text laid out with wrap (against strictly line-composed or line-bounded families); no wrap signal is predicted by Rank 1 (line composition) **and** by line-bounded Rank 2 (each line an entry or clause), so its absence does not separate Rank 1 from Rank 2.

## T5 (Gemini #8): historical nomenclator / page-level key control for R91

**Gemini, verbatim cells:** data "10b skeleton + 15th-c. style homophonic/nomenclator cipher changing per bifolium or section"; prediction "Tests whether R91 T3b/ISO or bifolium-level rank-aligned JSD detects realistic 15th-c. multi-table ciphers"; positive "Planted bifolium-keyed homophonic/nomenclator Latin & Italian"; negative "Plain Latin/Italian, Timm, single-key substitution Latin"; expected "Bifolium rank-aligned JSD exceeds Timm/plain range at z > 10"; falsified if "Voynich matches plain/Timm while real nomenclators fire cleanly"; discriminates "Toy synthetic keys (R91) vs realistic 15th-c. cipher systems".

**Plaintexts.** Bede and Dante laid on the 10b skeleton (`common91.lay_lang`), so every corpus shares pages, bifolia, sections, hands and Currier labels.

**Keyed systems** (all built with `lib104.encipher`, parameters from the Lavinde record as in R104: homophones "lavinde" (n, r two signs) plus two signs per vowel; 6 nulls per key at a 10% uniform rate; nomenclator code signs for the most frequent words up to 20% coverage). **Shared sign repertoire:** every key's signs are mapped one-to-one into one common pool of signs (the pool size is the largest per-key sign count), so keys differ in assignment, not in sign shapes, as Lavinde's keys reuse the same sorts (R101 README flag `shared_sort_with_other_keys`).
- KB-HOM: a new homophonic key per bifolium.
- KB-NOM: a new homophonic + nulls + nomenclator key per bifolium.
- KB-PART: a base key per text; each bifolium's key changes the signs of only 3 letters (drawn per bifolium), after Lavinde key 4, which differs from plain letters only for l, m, n.
- KS-HOM: a new homophonic key per section.
- K1-HOM (negative): one homophonic key for the whole text.

**Negatives (Gemini):** plain Latin (Bede), plain Italian (Dante), single-key substitution Latin (`lib10.substitution_encrypt`, seed 1), Timm (`sim37.f3_timm`, as R91). Added negative for the section scope: plain two-text Latin (Bede on Currier A bifolia, Caesar on Currier B bifolia; R84's PC-LS layout), which has natural vocabulary differences between sections.

**Tests.**
- R91 T3b and ISO exactly as R91 (`common91.Data`, `t3b_iso`, `token_null`, within-page body-token null), 200 seeds (R91 used 1999; 200 >= 30 is used for run time, and Holm is not needed because T3b/ISO are read against the control range, as R91 did).
- BIF-RAJ (new): for every bifolium b with >= 300 tokens, g_b = JSD(c_b, rest) - JSD(sort(c_b), sort(rest)), c = counts over the corpus's top-30 units plus "other" (R91's profile). Score = mean g_b. Two scopes: (S) rest = all other bifolia, null = tokens shuffled across all bifolia keeping each bifolium's token count; (B) rest = other bifolia of the same section x Currier stratum (strata with >= 2 such bifolia), null = tokens shuffled across bifolia within stratum. 200 seeds. Ratio = obs / null mean; z.

**Detection rule (per system, test and scope).** Detected if z > 10 (Gemini's level) and the ratio exceeds the largest ratio among the four Gemini negatives (and, for scope S, also the two-text Latin negative).

**Gate.** BIF-RAJ scope B detects KB-HOM, KB-NOM and KB-PART in both languages; scope S detects KS-HOM in both languages; K1-HOM and single-key substitution are not detected by either scope. R91 T3b/ISO have no gate: whether they detect page/bifolium keys is the question Gemini asks.

**Voynich verdict.** Voynich is "keyed-like" on a scope if it meets the detection rule there. FALSIFIED in Gemini's sense ("Voynich matches plain/Timm while real nomenclators fire cleanly") if the gate passes and Voynich's ratio on scope B lies within the negatives' range (<= the largest negative ratio or z <= 10). Scope S is reported but read with care: Voynich sections and Currier languages differ in glyph frequencies for reasons other than keys (R84), and the two-text Latin negative sets how much ordinary section vocabulary gives. Family reading: this concerns the "structured encoding" component (keys changing by page or section) rather than Rank 1 vs Rank 2 directly; the report will say so.

---

## Outputs

`results106/t1_reset.json`, `t2_within_hand.json`, `t3_wrapped_verse.json`, `t4_wrap.json`, `t5_keys.json`, `verdict.json`, `tables.md`, run logs. The report gives, per test: verdict against Gemini's prediction and falsifier, gate result, which family (Rank 1 vs Rank 2) it favours or that it does not separate them, controls, and limits.

---

## Addendum A (2026-11-22, before any round-106 statistic was computed): T1 is narrowed to the positive control R82 lacked

The review response (`docs/review/GEMINI2_RESPONSE.md`, PR #425) points out that round 82 already ran Gemini's test #6. R82 (`scripts82/REPORT82_LINE_COUPLING.md`, point 4 and deviation D3; `results82/measures.json`) measured, on corpus 10b with the same R80 ED1/LEX measures and the same position-stratified within-page null (200 seeds), the coupling of consecutive lines within a paragraph and across a paragraph break (statistic PARDROP: within obs/null minus across obs/null, against the null). It found no drop (ED1 obs/null 1.24 across vs 1.19 within, PARDROP z -0.8). R82's gate G4 failed because its real-paragraph controls (`herbal_entries`, `tang`, own layouts) had almost no within-paragraph ED1 coupling (z +0.7, -0.4), so R82 could not show that a reset is detectable.

The R82 test is equivalent to T1 (same metric, null and corpus), so **T1 does not rerun Voynich**. The R82 Voynich numbers are quoted from `results82/measures.json` (read when writing this addendum, as the coordinator asked for them to be cited: ED1 within z +12.1, across z +4.2, within/across obs-null ratios 1.19 / 1.24; LEX +6.4 / +1.6, 1.21 / 1.19; 3,388 within and 535 across pairs). No other R82 control number is used to set the rules below.

T1 now asks one question: **could R82's instrument have detected a paragraph reset at Voynich's pair counts?** It runs R82's own function `common82.measure` (unchanged) on the T1 control texts listed above: the skeleton positives P4 (Culpeper entries), P5 (round-63 herbal entries), P6 (Pliny paragraphs), the own-layout positive P1 (Culpeper, 8-word lines), and the negatives N1 (Culpeper concatenated on the skeleton), N2 (Bede continuous on the skeleton), N3 (DRIFT as specified). P2/P3 are dropped as positives because R82 already ran them (`herbarium`, `herbal_entries`) and they were powerless.

Statistics, from R82's PARDROP fields: e_w = within obs/null - 1, e_a = across obs/null - 1, excess ratio = e_a / e_w, dz = within z - across z, PARDROP z. Classification (replaces the T1 rule above; the page-bootstrap CI is dropped because `measure` does not return per-page across sums):
- RESET: dz >= +4 and excess ratio <= 0.5 and PARDROP_ED1 z >= +2.
- NO RESET: excess ratio >= 0.90 and within z >= 3.
- PARTIAL: otherwise with within z >= 3; NO COUPLING: within z < 3.

Gate: at least 2 of P4-P6 RESET, and N1-N3 NO RESET. If the gate passes, R82's "no drop" on Voynich counts as a powered result (Gemini's falsifier met: across/within ratio >= 0.90); if the positives are not RESET, R82's "no drop" stays descriptive. Note made now, before running: dz alone depends on the number of pairs (535 across vs 3,388 within), so a text with equal coupling across and within can have a large dz; the excess ratio is the deciding quantity, dz is Gemini's companion condition.
