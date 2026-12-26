> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 109 preregistration: per-unit keys (relabelling search) and three keys (H3K)

Date: 2026-11-22. Written and merged before any Voynich number of this round is computed. The pilot described in section 9 used control texts only.

## 1. The owner's question, verbatim

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner, follow-up (named hypothesis H3K): [project hypothesis, see Research Questions in the ledger]

His idea is that each unit (page, bifolium, section, scribe or paragraph) could use its own key. Gabriel de Lavinde's 1379 key book (round 101 data, `data101/cipher_alphabets_1379_1450/`) works this way: each correspondent had his own alphabet.

## 2. What is already known

- **Round 91** rejected keys signalled by visible paragraph openers.
- **Round 106 T5** showed that R91's tests cannot see keys held per bifolium or per section (T3b 1.00-1.02 on 10 keyed corpora). It also found that a bifolium-level rank-aligned JSD (BIF-RAJ) does see keyed corpora (10.7-60). But the Timm generator, which has no key, scores 37.3 on that statistic, and Voynich scores 8.19 (plain texts at most 2.2). So per-bifolium keys could not be separated from local copying drift.
- **Coordinator's count (descriptive, not a test):** the same word forms occur in every section (daiin, ol, chey, aiin, or), but their rates differ a lot. chedy, shedy and qokeedy are nearly absent from the pharmaceutical section, and daiin is about 3 times more common in herbal and pharmaceutical. A full substitution key per section would scramble spellings, and it doesn't. That leaves two open questions: partial key changes (a few glyphs remapped per unit), and key changes at a finer unit.

## 3. Hypotheses

- **H-KEY (per-unit keys).** At some unit level (Currier language, hand, section, bifolium, page group), units differ by a relabelling of the glyph inventory. Either the whole inventory is relabelled, or k glyphs are (a partial key).
  - Prediction: a non-identity relabelling of unit B onto unit A gives a role-agreement gain well above the gain between same-key halves of one unit.
  - Prediction: the recovered relabellings are consistent across triples (pi_AC = pi_AB o pi_BC).
- **H-SHARED (null).** All units share one key. The identity mapping is already near optimal, and any gain is what relabelling finds between same-key halves. Differences in vocabulary or topic do not produce a consistent relabelling.
- **H3K.** The manuscript uses a small number of keys, specifically 3. A mixture of K key variants (each a relabelling of one base model) fitted to page-level glyph transitions selects K = 3 over 1, 2 and 4.

## 4. Data

- **Voynich:** corpus 10b, `lib10.load_corpus("voynich_running", version="10b")`, ZL glyph units (`u`). It has 35,070 tokens on 207 pages.
- **Plaintext controls:** taken from `data10` (via `lib10.load_full_text`) and laid word by word on the same Voynich skeleton (`common91.lay_lang`, i.e. `sim37.lay`). Bede is the Latin text and Dante the Italian. Caesar (Latin) and Boccaccio (`italian_prose`) are used only for the topic-shift controls.
- **Timm:** `sim37.f3_timm` on the same skeleton (seed 109003).
- **Shuffled Voynich:** words shuffled within each page (`lib10.shuffle_tokens`, seed 109010). It is reported alongside Voynich. The statistic works inside words, so this control is expected to match Voynich. It is required by the ground rules and is not used to make the call.
- **Unit metadata:** taken from the skeleton. Section is `se`, Currier is `cu`, hand is `hd`, and bifolium is the quire plus bifolium from the ZL headers (`common42.zl_headers`, as in R106).

## 5. Core test: pairwise relabelling search (`scripts109/lib109.py`, `1091_pairs.py`)

### 5.1 Representation and score

- **Label set.** A unit becomes a glyph-transition count matrix over labels [g_1..g_K, OTHER, #]. The `#` label is the word boundary: # -> first glyph, and last glyph -> #.
  - For each pair, the labels are those with at least 10 tokens in either unit, ranked by maximum relative frequency and capped at K = 36.
- **Role score.** For each glyph g:
  - D_g = JSD(right-neighbour profile) + JSD(left-neighbour profile) + 0.25 * min(|ln f_A(g) - ln f_B(g)|, 2).
  - Profiles are rows or columns of the transition matrix, smoothed by add-0.5.
  - Weight w_g = (f_A(g) + f_B(g)) / 2.
  - S = sum_g w_g D_g, and lower is better.
- **Why roles and not words.** The score compares each glyph by its role: which glyphs precede it, which follow it, and where it sits in the word (the # transitions). It does not compare shared words. A key change moves a glyph's whole role onto another label. A topic shift changes which words occur but leaves the roles of glyphs in the language almost unchanged. This is how the statistic separates topic shift from key change, as the brief asks: the mapping has to improve glyph-transition and word-shape agreement, not vocabulary overlap.
- **Search.** The space searched is all permutations of the K glyph labels (OTHER and # stay fixed).
  - Four starts: the identity, frequency-rank alignment, and Hungarian refinement of each of these (scipy `linear_sum_assignment` on the per-glyph role-distance matrix, up to 4 rounds).
  - Each start is followed by a best-improvement transposition hill-climb (at most 60 steps).
  - The result is the best of the four.
  - **Restricted search:** the same climb from the identity, capped at 1, 2 or 4 transpositions.
- **Primary statistic: cross-validated gain G_cv.** Each unit is split into two folds by alternating lines.
  - The map is fitted on fold 1 of A and B, and the gain S(identity) - S(pi) is scored on fold 2. Then the folds are swapped, and G_cv is the mean of the two.
  - A map that only fits noise does not carry over to the other fold. A real key does.
  - The full-data map (fitted on all of A and B) is the one reported, and it is used for transitivity and recovery.

### 5.2 Unit levels and pairs (fixed by seed 109 from the skeleton; `results109/design.json`)

| level | units | pairs | triples |
|---|---|---|---|
| Currier | A, B | 1 | none (2 units) |
| hand | 1-5 | all 10 | all 10 |
| section | the 6 sections with >= 500 tokens (astronomical, 279 tokens, dropped) | all 15 | all 20 |
| bifolium | 42 bifolia with >= 300 tokens | 30 (15 within the same section x Currier stratum, 15 across) | 20 random |
| page group | consecutive pages in manuscript order inside one section, merged until >= 600 tokens (41 groups) | 30 random among size-matched pairs (size ratio <= 1.5) | 20 random |

Restricted searches (1, 2 and 4 swaps) are run at the Currier, hand and section levels.

### 5.3 Null: same-key splits

- For each pair there are 30 seeds. Seed s splits unit A (even s) or unit B (odd s) into two halves of matched token count. Pages are dealt at random when the unit has at least 4 pages, otherwise lines are dealt.
- G_cv is computed between the two halves in the same way as for the observed pair. The two halves share one key by construction, so this is the "same-key random split of the same unit" baseline.
- **Level statistic.** T = the mean of G_cv over the level's pairs. The level null is T_s = the mean over pairs of the seed-s baseline, which gives 30 values.
  - From these: mean, sd, z = (T - mean) / max(sd, 0.002), ratio, and empirical p.
  - The sd floor exists because on natural texts the null is exactly 0 with sd 0 (pilot).
- **Testing.** One-sided normal p from z. Holm across the 5 levels within each corpus, alpha 0.05.

### 5.4 Transitivity

For each triple (A, B, C), the full-data maps pi_AB, pi_BC and pi_AC are computed on the triple's common label set. Transitivity = the weighted share of C-labels moved by pi_AC or by pi_AB o pi_BC on which the two agree (weights = C counts). A triple with no moved label is "no moves".

### 5.5 Call rule per level (fixed)

A level is called **KEYED** only if all of the following hold:
1. Holm-adjusted p < 0.05.
2. Effect T - mean(T_s) >= 0.02.
3. At least half the triples have moves.
4. Mean transitivity over the triples with moves is >= 0.60.

Other outcomes:
- **RELABELLING GAIN WITHOUT CONSISTENCY** (drift-like, not a key): 1 and 2 hold but 3 or 4 fails.
- **NO GAIN:** 1 or 2 fails.
- **Currier level:** there are no triples, so it can be at most "gain", never "keyed".

### 5.6 Positive controls (planted per-unit keys, Latin = Bede and Italian = Dante, on the Voynich skeleton)

Keys are planted per section and per bifolium. Each planted corpus is run at its planted level.
- **full:** an independent random substitution key per unit.
- **p2, p4, p8 (partial):** one base key. In each unit, k letters chosen from the 15 most frequent are cyclically reassigned (k = 2, 4 or 8 glyphs remapped).
- **lav (Lavinde-style):** per unit, `lib104.encipher` with Lavinde parameters from the data101 keys. That means 2 homophones for each vowel and for n and r, 6 nulls at 10%, and a one-sign nomenclator covering 20% of tokens. Each unit's signs are then dealt into one shared sign pool by a permutation specific to that unit (the R106 construction).

**Recovery.** Of the B-labels whose plaintext differs between the two units (the labels that need a remap), recovery is the share that the full-data map sends to an A-label with B's plaintext. The false-move rate is reported for the labels that need no remap. Lavinde truth comes from aligning words with no nulls and no code.

**Gate G-POS (all must hold, both languages, both planted levels):**
- (a) **Recovery.** Mean recovery >= 0.80 for full, p2, p4 and p8.
- (b) **Detection.** KEYED call at the planted level for full, p4, p8 and lav. p2 is reported, as the brief asks for detection down to k = 4.
- Lavinde recovery is reported with a target of 0.80 but is not gated. Homophone pools and nomenclator signs are not one-to-one relabellings.

### 5.7 Negative controls

Plain Latin, plain Italian, single-key substitution (Latin and Italian), Timm, and four topic-shift texts, all run at all 5 levels. In each topic-shift text the vocabulary changes by section under ONE key:
- **topic2:** herbal, biological, cosmological and text_only take text 1 (Bede or Dante); stars, pharmaceutical and astronomical take text 2 (Caesar or Boccaccio).
- **topicdis:** each section bans a random set of word types covering half the tokens and reads the source text skipping them. This is the analogue of chedy being absent from pharmaceutical.

**Gate G-NEG:** none of these is called KEYED at any level.

### 5.8 Voynich verdict (core)

- **If G-POS and G-NEG both pass:** each level gets KEYED, GAIN WITHOUT CONSISTENCY, or NO GAIN. A KEYED level reports its recovered mappings (glyph -> glyph per pair, with the share of pairs that agree) and its transitivity.
- **If either gate fails:** the instrument is not certified. Voynich numbers are reported as descriptive only, and no level is called.

A recovered glyph mapping between units is a structural correspondence, not a reading. No meanings.

## 6. H3K: number of keys (`1092_mix.py`)

- **Units.** Pages with >= 80 tokens. There are 147, and the set is identical on every laid corpus.
- **Model.** A mixture of K key variants, K = 1..6.
  - Component 0 is the identity on a base transition model. Each other component k carries a relabelling pi_k of that base model.
  - A page's log-likelihood under component k is sum_ij C_page[i, j] log P_base(pi_k(j) | pi_k(i)), with the base model smoothed by add-0.5.
  - The labels are the corpus labels with >= 20 tokens, capped at 36.
- **Fit: classification EM (12 iterations).**
  - Each component's relabelling is climbed onto the model built from all other components (leave-component-out), starting from its current map and from the identity.
  - Initialisation, with 6 random starts each:
    - k-medoids on each page's map to the pooled model;
    - k-medoids on each page's identity role-score profile against the 12 largest pages;
    - k-medoids on each page's map to the best (K-1)-component base;
    - one split start per component of the best (K-1) fit (2-medoids on the role-score profile).
  - The fit with the best training likelihood is kept.
- **Held-out likelihood.** Each page is split into two folds by alternating lines. The model is fitted on one fold, and the other fold is scored with the page's fitted component, both ways. The result is HLL(K) in nats per transition. Increment Delta_K = HLL(K) - HLL(K-1). BIC is not used, because the parameters of a permutation are discrete and the BIC penalty is not defined for them. Held-out likelihood is the selection criterion.
- **Permutation null.** 30 seeds. Words are shuffled globally across pages (`lib10.shuffle_tokens(..., "global")`), keeping page sizes, and the model is refitted. Q_K = the 95th percentile of the null Delta_K.
- **Selection.** K-hat = the smallest K such that Delta_{K+1} <= max(Q_{K+1}, 0.001), searched upward from K = 1. K = 6 if every increment passes.
- **CI.** 30 bootstrap resamples of pages (with replacement), each refitted and selected with the same thresholds. Reported: the K-hat distribution, a 90% interval, and the share of resamples with K-hat = 3.
- **"K = 3 supported over 1, 2 and 4"** requires all of:
  - K-hat = 3;
  - Delta_2 > Q_2 and Delta_3 > Q_3;
  - Delta_4 <= max(Q_4, 0.001);
  - at least 50% of bootstrap resamples give K-hat = 3.
- **Cross-tabulation.** The pages in each key group are cross-tabulated against Currier A/B, the 5 hands, sections, quires and bifolia, with Cramér's V and the adjusted Rand index. The recovered relabellings between groups are listed.
- **Positive control (gate G-H3K-POS).** Texts with exactly K = 1, 2, 3 and 4 planted partial keys (Latin, k = 4; key 1 = base), laid on contiguous quire blocks of near-equal token mass. Also Latin K = 3 with k = 8, and Italian K = 3 with k = 4. The method must return K-hat = the true K on every one.
- **Negative (gate G-H3K-NEG).** topic2-Latin and topicdis-Latin (one key) must give K-hat = 1. Timm is reported, not gated.
- **Earlier "works on some parts, not others" patterns, checked against the K groups.** Overlap is reported as Cramér's V and ARI against the partition each pattern implies:
  - Currier A vs B in general (round 10 foundation, R84);
  - R98: Currier A inconclusive while B gives the "selected set";
  - R84: the A/B difference sits in word cores, in herbal and in the hand-3 stars cell;
  - R106 T2: the section difference is core vs edge within hands 1 and 3;
  - R105 T1: herbal A hand 1 vs B hands 2-3;
  - R106 T5: section-scope BIF-RAJ 18.6.

Structural only: a key group is a set of pages whose glyph roles fit one relabelling, not a reading.

**H3K verdict.** If both H3K gates pass, report K-hat with its CI and whether K = 3 is supported. If a gate fails, the instrument is not certified and the Voynich numbers are descriptive only.

## 7. Seeds and fixed numbers

- Design: seed 109.
- Pair null seeds: 109*100000 + level*1000 + pair index.
- Corpora seeds are written in `1091_pairs.build`.
- H3K null seeds: 109100 + s. Bootstrap seeds: 109200 + b.
- 30 null seeds everywhere. Threads: 2 processes, BLAS 2 threads, nice 10.

## 8. Outputs

- `results109/pairs_<corpus>.jsonl`: per-job checkpoints.
- `results109/design.json`.
- `results109/mix_<corpus>.json`.
- `results109/verdict.json`.
- `scripts109/REPORT109_PER_UNIT_KEYS.md`: verdict first, the project owner verbatim, recovered mappings with consistency checks, controls, limits.

## 9. Pilot (controls only, before this prereg; disclosed)

Before freezing the parameters, the statistic was tried on Bede-based controls. No Voynich text was used.
- **Section level, uncross-validated gain:**
  - Plain and single-key texts give exactly 0 (the identity is optimal), and so do same-key splits.
  - Planted keys give 0.28-1.0, with every remapped glyph recovered.
  - topic2 gives at most 0.001 (with 2 spurious moves), and topicdis gives 0.
  - Timm gives 0.03-0.08 against a split null of 0.015-0.044.
- **Bifolium level:**
  - Timm gains (0.14-0.26) carry over in cross-validation, because copying drifts between bifolia.
  - Transitivity separated Timm (mean 0.12) from planted keys (0.99), and topic2 had 0 or no moves. That is why transitivity is part of the call rule.
- **First mixture version:** a pooled-model target, which failed to separate K = 2. That led to the leave-component-out climb, the role-score-profile initialisation and the split starts.
- **Final mixture version on controls:** it returned the true K for planted K = 2, 3 and 4 (Latin k = 4, Latin K = 3 k = 8, Italian K = 3 k = 4) with one null seed each. K = 1 and topic2 were flat. Timm kept rising slowly to K = 5-6, slightly above its single null (+0.004 to +0.010 per step), so Timm is expected to select a large K.
- The min-effect 0.02, the transitivity 0.60 and the sd floor 0.002 were set from these control numbers and are fixed now.

## 10. Limits known in advance

- One transcription (ZL, corpus 10b) and one glyph carving. A key acting on sub-glyph strokes, or on a different carving, is not tested.
- Relabelling covers substitutions of glyph labels. A key that adds or removes glyphs (nulls), maps one glyph to two, or encodes whole words (a nomenclator) shows up only partly. The Lavinde control measures how much.
- Paragraph-level keys are not tested here: paragraphs are too small for the role statistic. R91 covered keys signalled by openers.
- The Voynich glyph inventory may contain near-equivalent glyphs, whose roles overlap as in Timm. A relabelling between them can give a gain without being a key. The transitivity rule is there for this.
