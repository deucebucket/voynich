# Round 107 preregistration: a positive Rank-2 simulator against Rank 1 and a hybrid (Gemini second look, test #5)

Written and merged **before any round-107 simulator has been run or tuned**. Known before writing: the published values of the constraints listed below (rounds 63, 70, 74, 79, 80, 82, 83, 98, 104, 106) and, from a timing probe of the imported metric functions on Voynich EVAL only (no simulator, no control), that each function runs on corpus 10b. No simulator output, no control output and no Voynich half-split spread has been computed. Deviations go in the report's "Deviations" section.

Scripts `scripts107/107x_*.py`, library `scripts107/lib107.py`, results `results107/`, report `scripts107/REPORT107_RANK2_SIMULATOR.md`. Issue context: Gemini second look 2026-11-22 Section 4 (Rank 1 and Rank 2 tied), Section 5 test #5, Section 8 open question 3; `docs/review/GEMINI2_RESPONSE.md` S5-5 ("the largest gap on the board"); review 3 test 1. No decipherment is attempted, no meaning is assigned to any word, and the source entries are only a statistical vehicle.

## Question

Rank 1 ("a line-composed slot or table generator with neighbour coupling") and Rank 2 ("line-bounded natural entries under a structured verbose or syllabic encoding with positional edge rules") are tied on certified constraints because no realistic Rank-2 simulator has been built (every earlier verbose or squeeze run used running prose on the Voynich skeleton; round 83 used one-parameter squeezes). Round 107 builds the best honest version of each family with **the same edge rules, the same number of tunable parameters and the same tuning effort**, plus a hybrid (Rank 3: nomenclator / shorthand of short entries plus edge grammar) and round 104's cipher generators as the negative, and scores all of them against all certified constraints at once on held-out pages.

## Data and split

- Voynich: corpus 10b `voynich_running` (35,070 tokens, 207 pages) in lib10 units. Labels: corpus 10b `voynich_all` tokens whose round-78 layout (`scripts78/lib78.layout_of`) is `LABEL` (1,199 tokens, 57 pages).
- Split: round-53 quire halves (`scripts53/common53.half_pages`): FIT = quires D E G N O S T (19,783 running tokens, 433 label tokens), EVAL = quires A B C F H I J M Q (15,287 running tokens, 374 label tokens). This is the split round 98's C3a / phi_ex numbers use.
- Simulators write a word for every running token and every label token of the scored half, keeping the skeleton (page, line, paragraph, section, Currier, `brk`). Tuning uses FIT pages only; the verdict uses EVAL pages only.
- Rank-2 / Rank-3 source: Culpeper, *Pharmacopoeia Londinensis* (1653; EEBO-TCP A35381, CC0; `data62/culpeper_tokens.json`, catalogue of simples and of compounds): 674 entries (the `div` of each word), median 124 words. Real short herbal and recipe entries with recurring formula phrases. Words: alphabetic tokens and the four apothecary unit signs; pure digit tokens dropped. Entries alternate between source halves (odd entry index -> FIT source, even -> EVAL source). Sensitivity arm (reported, not in the verdict): Pliny, *Naturalis historia*, Latin, lines 38,000-51,500 of the naibbe-repo text (the medicinal-plant books), blank-line paragraphs as entries, run at the Culpeper-tuned settings.

## Target constraint battery (19 metrics, 13 constraints). Every metric is imported from existing round code

| id | constraint | metric | imported from |
|---|---|---|---|
| closure | C1 closed lines | round-70 G over line breaks / size-matched within-line G | `scripts104/lib104.closure_ratio` |
| F1 | C2 boundary F1 about 0.855 | one-glyph boundary F1, KN order 2, 10 folds | `scripts76/common76.metrics` (`F1`) |
| R_ls | C3a | line-start front-unit rate R_prereg, prefix set s/d/t/y, re-carved, length-matched | `scripts98/980_lib` (`score`, `recarve_tokens`) |
| bare_ratio | C3a bare-stem depletion | Y5 bare-stem line-start / line-middle ratio | `scripts53/common53.y_linestart` |
| mg_cov | C4 line-final m/g | share of lines ending in an m/g word (round 63 C1) | `scripts63/lib63.column_stats` |
| mg_excl | C4 | share of m/g tokens that are line-final (round 63 C3) | `scripts63/lib63.column_stats` |
| h2 | C5 | conditional glyph entropy | `common76.metrics` (`h2`) |
| wl | C5 | mean units per word | `common76.metrics` (`wl`) |
| ttr | C5 | type/token over 2,000-token windows | `common76.metrics` (`ttr`) |
| qo_o | C6 | qo/o twin pair share | round-36 `find_pairs` via `scripts37/common37` |
| ch_sh | C6 | ch/sh twin pair share | same |
| later_rarer | C6 undirected | share of close twin events whose later form is rarer | `scripts51/513_twins.analyse` |
| D_lang | C7 far from plain languages | round-79 seven-measure profile distance (round-79 own-half scale) to the nearest of the 17 round-79 language corpora, first 11,000 tokens | `scripts79/791_profile.profile`, `793_verdict.raw` |
| lab_o_ex | C9 | page-mean (label o-initial share minus same-page paragraph o-initial share), pages with both | `lib78.f_o`, round-78 contrast |
| lab_att | C9 | share of label tokens whose exact type occurs in running text on another page of the half (round-85 S2) | round-85 definition |
| nwce | C10 within-line order | next-word conditional entropy / mean of 30 within-page shuffles | `lib10.next_word_cond_entropy`, `lib10.null_dist` |
| cpl | R80 / R82 one-edit line coupling | ED1 lag-1 obs/null ratio, position-stratified within-page line null, 100 draws | `scripts80/common80.analyze` via `scripts83/common83.line_metrics` |
| phi_ex | R98 length-matched line-start departure | phi minus its ADD-null mean, 30 nulls | `scripts98/980_lib.score` |
| rho_wrap | R106 T4 no wrap | rho_w(room left on line n, units of the first word of line n+1), round-106 text room (page p90 of line length in units plus spaces, minus line length), consecutive lines of one paragraph | `scripts106/1064_t4_wrap.rho_w` |

The few lines of glue that are not a function call (the C9 page contrast and attestation share, the R106 text-room table on a token list, the R79 distance with the round-79 scale rule) follow the cited definitions exactly and are disclosed in the report.

## Yardstick and per-metric criterion

- Target: the Voynich value on the scored half (FIT for tuning, EVAL for the verdict).
- Spread: sd_half = the sd of the metric over the 60 halves of 30 random equal-token page splits of the full corpus (`lib104.half_ranks`, split seeds 107001-107030), labels following their pages.
- **A metric fits iff |mean over 30 seeds - Voynich EVAL| <= 2 sd_half.** C7 is one-sided (Voynich is far from languages; a simulator fits iff mean D_lang >= Voynich D_lang - 2 sd_half). A metric that is undefined (nan) for a text misses.
- **A constraint is met iff every one of its metrics fits. Overall pass rule: a family "meets all constraints" iff it meets all 13.**
- Reported beside it: the number of constraints met, the number of metrics fitting, the share of seeds in which each metric fits, and D = RMS over metrics of min(|z|, 10), z = (mean - Voynich EVAL) / sd_half (C7 one-sided: z = min(0, .)), with a 2,000-draw seed bootstrap 95% interval.

## Shared edge rules (identical for every family, calibrated on Voynich FIT, not tuned)

- **E1 line start**: round 98's any-word spelling rule SPELL (`980_lib.calibrate(...)["spell_any"]` on Voynich FIT, prefix set s/d/t/y, `980_lib.spell_any`) on every eligible line (round 51: paragraph line, not paragraph-initial, at least 3 words). Applied on re-carved units; a prefixed d/t/s before ch is written back as dch/tch/sch (the lib10 unit).
- **E2 line end**: per section x Currier cell, the Voynich FIT share c of lines (>= 2 words) ending in an m/g word; for each generated text the cell's own pre-rule share b is measured and every line's last word is turned into an m/g word with probability max(0, (c - b) / (1 - b)): its last unit is replaced if it is one of n r l y s o, else m/g is appended; m versus g by the FIT ratio of line-final m to g.
- **E3 label front**: Voynich FIT label o-initial share s; generated labels get o- with probability max(0, (s - b) / (1 - b)) (b = the text's own label o-initial share): a qo- first unit becomes o, any other first unit gets o prepended.

## The simulators (4 tunable parameters each)

Shared generator material: slot and chunk pools of the round-37 generator (`scripts37/sim37.pools`: pre / core / suf slots and positional 1-3-unit chunk pools ini / med / fin) computed **on Voynich FIT pages only**; one-edit variants by `sim37.edit` (twin swaps, prefix or suffix replacement from those pools); round-53 FIT junction tables T, P (`results53/fit.json`).

**R1 Rank 1: line-composed slot / table generator with neighbour coupling** (the round-37 F4 / round-53 LG_grille table walk, upgraded). A table of R rows per section x Currier cell (each row = pre, core, suf drawn from the FIT pools with weights count^alpha), words read by the grille walk (row r, r + d1, r + d2, pointer advancing; round-37 f4); within the line, the next word is chosen among 8 table candidates with weight (T[last unit][first unit] / P[first unit])^lambda (round-53 J rule); line coupling: each word after the first is, with probability c, replaced by a `sim37.edit` variant of a random word of the previous line on the page (undirected one-edit drift, the round-53 gsc3 copy-edit restricted to lag 1). Labels: read from a separate label table per page. Tunable: R in [10, 400] (log scale), alpha in [0.2, 1.5], lambda in [0, 3], c in [0, 0.5].

**R2 Rank 2: line-bounded natural entries under a syllabic / verbose encoding**. Source words split into orthographic syllables (vowel-group nuclei; one consonant between nuclei goes right, two or more split after the first). Codebook: each syllable type (in descending source frequency) gets a code of 1-3 glyph units drawn without replacement, weighted by chunk frequency, from the FIT chunk pools, so the low h2 comes from the encoding: with probability pi a syllable type has three position codes (word-initial from ini, word-medial from med, word-final from fin), otherwise one code from the pooled chunks used everywhere; a one-syllable word gets a pre slot unit plus a fin chunk. Code length k is drawn per syllable type from the two-point law around m (m <= 2: P(1) = 2 - m, P(2) = m - 1; m > 2: P(2) = 3 - m, P(3) = m - 2). Homophones: every code has one `sim37.edit` variant; the variant last used for a syllable type is kept with probability 1 - v, otherwise switched (persistent choice, so nearby repeats of a word differ by one glyph). Word spaces = source word spaces. Lines: a paragraph start begins a new entry; every other line continues the current entry where the previous line stopped with probability kappa, else begins the next entry; a line never spans an entry boundary (if the entry has fewer words left than the line needs, the next entry begins). Line coupling therefore comes from the source (consecutive lines of one entry share formula phrases) and from homophone persistence. Labels: entry-initial words (alphabetic, >= 4 letters) of random entries of the source half, encoded with the same codebook. Tunable: m in [1, 3], pi in [0, 1], v in [0, 0.6], kappa in [0, 1].

**R3 Rank 3: hybrid nomenclator / shorthand of short entries**. Same source, line laying (kappa) and labels as R2. The most frequent source words up to token coverage cov get a whole-word code (a pre + core + suf word from the FIT slot pools, unique per word, rank-aligned: frequent words take frequent slot material); every other word is written as shorthand: its first t syllables (t = floor(trunc), plus one with probability trunc - floor(trunc)) as 1-2-unit syllable codes from the pooled chunks, followed by a final sign chosen by the word's last letter (letters rank-mapped by frequency onto the FIT word-final unit distribution). Homophone persistence v on whole-word codes as in R2. Tunable: cov in [0.1, 0.8], trunc in [1, 3], v in [0, 0.6], kappa in [0, 1].

**Negatives N1, N2: round 104's cipher generators** (`lib104.encipher`, no tuning): N1 = C_lavinde (homophones), N2 = E_c10_len2 (nomenclator), the best-by-D settings of those families on Bede in round 104, applied to corpus 10b `latin_bede` on the Voynich skeleton (labels: random Bede words enciphered with the same key). Cipher signs are rank-mapped onto Voynich FIT units by frequency (extra signs merge onto the rarest units) so glyph-level metrics are defined, then E1-E3 are applied. 30 seeds each.

**Controls** (battery on EVAL pages, as in every round): Bede, Dante (corpus 10b, letters as units), substitution-encrypted Bede (`lib10.substitution_encrypt`, seed 1), the Timm-style fake (`scripts51/common51.control("timm")`), and token-shuffled Voynich (within page, 30 seeds). Expected: Bede, Dante and encrypted Bede miss at least 3 constraints each (C2, C5 and C7 at least); encrypted Bede equals Bede on every symbol-invariant metric; shuffled Voynich misses C10 and R80/82 (a within-page shuffle removes word order and line coupling). Voynich FIT scored against the EVAL target is reported as the own-text reference (not a gate: m/g rates and C3a vary by section and the halves differ in section mix).

## Fitting budget (identical for R1, R2, R3)

- 4 tunable parameters each (above). Edge rules E1-E3 are fixed calibrations, not tuning.
- 64 candidate settings per family: 48 from a seeded Latin hypercube over the four ranges (seed 107500 + family index), then 16 sequential local steps (each a Gaussian perturbation of the current best, sd 10% of each range, clipped). Each candidate is generated with 2 seeds on FIT pages (FIT source half) and scored with the full battery against the Voynich FIT values; objective = the mean over the 2 seeds of D (above, with FIT targets and sd_half). The tuned setting is the candidate with the lowest objective. No candidate is ever scored on EVAL during tuning.
- Tuning logs are appended per candidate (`results107/tune_<family>.jsonl`), so an interrupted run resumes.

## EVAL scoring

At the tuned setting, 30 seeds (107100-107129) per family on EVAL pages with the EVAL source half; N1, N2 and the shuffled control also 30 seeds. Per metric: mean, sd over seeds, z against sd_half, fits / misses, share of seeds that fit.

## Positive control (gate)

10 further seeds per family for R1, R2, R3 and N1 (107200-107209), scored on EVAL. Each held-out text is assigned to the family whose centroid (the 30-seed EVAL mean) is nearest in the space of the 19 metrics scaled by sd_half (Euclidean, |z| capped at 10, metrics undefined for a text dropped from that comparison). **Pass iff at least 80% of the 40 held-out texts are assigned to their own family and no family is below 6 of 10.**

## Verdict rules (fixed in advance)

- Instrument: valid iff the positive control passes and the control expectations hold (Bede, Dante, encrypted Bede each miss >= 3 constraints; shuffled Voynich misses C10 and R80/82). Otherwise the verdict is "inconclusive (instrument)" and the table is descriptive.
- If exactly one of R1, R2 meets all 13 constraints: "<that family> meets every certified constraint and the other does not; the tie is broken in its favour, for these implementations".
- If both meet all 13: "tie persists: both families meet every certified constraint"; the splitting predictions below become the deliverable.
- If neither meets all 13: "neither family meets all constraints as built". Then a lean is stated only if one family meets at least 2 more constraints than the other **and** its D bootstrap interval lies entirely below the other's ("Rank X is closer, not sufficient"); otherwise "tie persists (neither meets all)".
- R3 is reported against both by the same rules. N1 and N2 are expected to meet fewer constraints than each of R1, R2, R3; if a negative meets as many as a positive family, that is stated as a weakness of the battery.
- Per constraint, the report lists which families meet it, so the constraints that separate the families (met by one, missed by the other) are explicit.

## Predictions that would split the families

The report lists every metric where the tuned R1 and R2 seed means differ by more than 4 sd_half (both the side Voynich lies on and whether Voynich fits either), and states, for each family, the untested consequences of its mechanism that a later round can test (for example: R2 predicts that coupling and vocabulary reset at entry boundaries and that line-start words depart from mid-line words through entry-initial vocabulary; R1 predicts coupling insensitive to paragraph boundaries). These are proposals, not verdicts.

## Limits stated in advance

One source text for the verdict (English with Latin titles; Pliny Latin only as sensitivity), one implementation per family, 64 tuning evaluations each; the battery's constraints are not independent (several come from one transliteration); C4 coverage and C9 o-share are partly by construction through the shared edge rules (their exclusivity, attestation and the other metrics are not); the result is about these implementations, not the families in general.

## Outputs

`results107/voynich_ref.json` (Voynich FIT / EVAL values, 60 halves, sd_half), `results107/tune_R1.jsonl`, `tune_R2.jsonl`, `tune_R3.jsonl`, `results107/eval.json`, `results107/controls.json`, `results107/posctrl.json`, `results107/pliny.json`, `results107/verdict.json`, `results107/tables.md`. Every long job writes a progress log in `results107/` and resumes from its checkpoint.
