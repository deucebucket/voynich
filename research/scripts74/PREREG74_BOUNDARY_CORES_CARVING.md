# Round 74 preregistration: one-glyph boundary F1 across contenders, core-only entropy, and carving / transliteration robustness (issues #291, #34, #36)

Written 2026-11-21 and merged before any round-74 number is computed. Refs #291 (review proposal 4, `review/REVIEW_37_68.md` section 5 test 4), #34 and #36 (carving and transcription robustness), and the outside audit `docs/review/gemini_audit_2026-11-21.html` (its suggestions are treated as suggestions; every number it quotes is re-measured here or not used). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

Two certified constraints carry much of the current ranking of contenders: **C1** lines are closed (round 70: no glyph-level dependence across the line break after stripping the line edges; K42), and **C2** a word boundary is predicted from the previous glyph alone at F1 0.86 (K43). The low conditional glyph entropy (h2 about 2.62, K46/K29) is the third leg. Three cheap questions follow:

- **A** Does every surviving simulator family reach Voynich's one-glyph boundary F1, and does F1 separate the families? (#291)
- **B** Is the low h2 an edge effect (position-locked word-initial and word-final units), or do word cores stay low-entropy once the edges are stripped?
- **C** Do C1 and C2 (and low h2) hold under the other transliterations and under other carvings of EVA into units? (#34, #36)

Known before this file (disclosure): the K43 numbers (one-glyph F1 0.86, review spot rerun, fold 0; Dante 0.00, Bede 0.26; pinyin 0.99 as quoted in issue #291), round 44's order-5 boundary F1 0.877-0.906 per fold and NN F1 0.883 (`results44/ngram_real.jsonl`, `results44/tables.md`), h2 2.62 (round 1 / K29), the round-70 tables (S0 G break z +0.02 vs matched within-line z +36.3; `results70/tables.md`), round 8's carving table (`REPORT8.md` Part B), and the audit's list of edge units (qo, q, dch, sh, ch initial; n, m, g, y, r final), which is **not** used: the edge sets are derived by the rule below. No round-74 statistic has been computed by the author of this round.

## Definition of the one-glyph boundary F1 (used in A, B and C)

Exactly round 44 / the review's spot rerun (`review/checks/B/chk44.py`), code reused from `scripts44/lm44.py`:

- A corpus is a list of words, each a list of units. Units are recoded by frequency rank in that corpus (`lm44.rank_map`: id 0 boundary, 1..62 the 62 most frequent units, 63 all rarer units). Stream `w1 _ w2 _ ...` (`lm44.to_stream`); lines and pages are not marked.
- Folds: `lm44.fold_split(words, f)` (10 contiguous blocks; test = block f, val = first half of block f+1, train = the rest).
- Model: interpolated Kneser-Ney of order 2 (`lm44.KN(train, 2)`); at every test position the boundary is predicted when P(boundary | previous symbol) > 0.5 (level 2). F1, accuracy and base rate from `lm44.boundary_stats` over all test positions.
- **Primary statistic: the mean F1 over the 10 folds.** Fold 0 alone is reported beside it (it is what the review's 0.86 is).
- A vectorised re-implementation of the level-2 KN boundary probability may be used for speed only if it reproduces `lm44.KN(train, 2)` boundary decisions and F1 exactly (to 1e-9) on Voynich, Bede and Dante, fold 0 and fold 5; the check is logged in the results.

**Glyph-shuffle null (used in A, C):** the units inside each word are permuted (word lengths, unit inventory and word order kept; position of each unit inside its word destroyed), seeds 7401-7430 (30 seeds); F1 recomputed with the same 10 folds. Reported: obs, null mean, null sd, z, ratio.

## Part A: one-glyph boundary F1 across contenders (#291)

**Voynich.** `lm44.voynich_tokens()` (corpus 10b, round-44 tokenizer). Halves: Currier A pages, Currier B pages (token field `cu`), first half and second half of the running text by token order.

**Real-language controls.** The round-44 corpora (`lm44.build_all()`): latin_bede, italian_dante, hebrew, arabic, greek, german, turkish, nahuatl, quechua, chinese_pinyin (positive: expected near 0.99), enc_latin (letter substitution of Bede, must equal Bede: pipeline check), timm (round-44 Timm-style fake), noise (Voynich word lengths, i.i.d. Voynich unit frequencies), voynich_shuffled (words permuted within pages). Plus every corpus of the 15b pool `data15/corpora/*.json` whose name has no `__` (alternate scripts are skipped), size-matched to Voynich's unit count with `lm44.size_match`; a pool corpus smaller than that is used whole and flagged.

**Contender simulators.** Every setting in `SETTINGS` of `scripts37/sim37.py`, `scripts47/sim47.py`, `scripts53/sim53.py`, `scripts54/sim54.py` and `scripts58/sim58.py`, generated with each module's own `make(name, seed)` for seeds 0, 1, 2 (units = token field `u`, the module's own unit carving). Families for the readout:
- **grille / table / slot**: 37 F4 `grille_*`; 47 `grille_cell_*`; 53 `LG_grille`; 54 `W_grilleF*`, `W_rugg`, `W_slot`.
- **line-grammar grille** (a subset reported on its own): 53 `LG_grille`, 54 `W_grilleF`, `W_grilleF_G53`, `W_grilleF_noPO`, `W_rugg`, `W_slot`.
- **self-citation / Timm**: 37 F3; 47 `sc_*`, `gsc*`; 53 `LG_gscL*`, `LG_gsc3`; 54 `W_timmL`.
- **verbose / squeezed** (incl. re-spaced): 37 F1; 47 `t9_bede_*`; 54 `W_verbLat`; 58 `V_*`, `I_*`, `SEL_seq`.
- **abbreviation**: 37 F2; 47 `abbr_heavy_*`; 53 `LG_abbr`; 54 `W_abbrLat`, `W_abbrIt`; 58 `A_*`.
- **known negative / spacing controls** (reported, not a family in the verdict): 37 F5 `log*`; 58 `VOY_orig`, `VOY_learn` (Voynich FIT words re-spaced).
A setting that fails to generate is listed as a deviation and left out.

**Positive control (planted terminal class).** latin_bede (round-44 corpus) with a terminal glyph class planted: with probability p a new symbol drawn uniformly from {X, Y, Z} is appended to each word; p in {1.0, 0.85, 0.5}, 30 seeds each (7501-7530).

**Instrument check (all must hold, else Part A is reported as inconclusive):** planted p = 1.0 mean F1 >= 0.95 and p = 0.85 mean F1 >= 0.85; chinese_pinyin F1 >= 0.90; latin_bede and italian_dante F1 <= 0.40; enc_latin F1 equal to latin_bede (to 1e-9); Voynich glyph-shuffle null z >= 3.

**Readout.**
- Per setting: mean F1 over its 3 seeds (each seed the 10-fold mean), sd over seeds, and the glyph-shuffle null for seed 0 (30 seeds).
- A setting **reaches** Voynich if its F1 >= F1_Voynich - 0.05, and **matches** if |F1 - F1_Voynich| <= 0.05.
- Per family: number of settings that reach / match, min, median and max F1.
- **Separation:** for each pair of families, AUC (Mann-Whitney) over their setting-seed F1 values, and whether their ranges overlap. F1 "separates" two families if AUC >= 0.9 or <= 0.1. Also per family the share of settings within +-0.05 of Voynich (a family can contain both reaching and non-reaching settings).
- Languages: F1 per corpus; the share of the language pool that reaches Voynich.

## Part B: core-only entropy

**Edge units, derived from each corpus itself.** Over all words of at least 2 units, for every unit type: n = its occurrences in such words; initial share = occurrences at position 0 / n; final share = occurrences at the last position / n. Initial set I = units with initial share >= 0.70 and n >= 100; final set F = units with final share >= 0.70 and n >= 100. A unit may be in both. The derived sets are reported for every corpus (Voynich: compared with the audit's list, which is not used otherwise).

**Strip.** For each word: if it has >= 2 units and its first unit is in I, drop the first unit; then, if it still has >= 2 units and its last unit is in F, drop the last unit. At most one unit per edge. The result is the word's **core**.

**Measures (raw words and cores):** h2_cat = `lib10.bigram_conditional_entropy` over the concatenated unit stream with no separator (the round-1 definition behind 2.62); h2_in = H(X2|X1) over adjacent unit pairs inside words only (plug-in, same entropy primitives); unit inventory; mean units per word; boundary F1 (definition above, cores as words).

**Core null:** units permuted within each core, 30 seeds (7601-7630); h2_cat and h2_in of the shuffled cores: mean, sd, z, ratio.

**Positive control (edge markers on languages).** latin_bede and italian_dante (round-44 corpora) get synthetic edge markers as new symbols: initial markers I1..Ik (k = |I_Voynich|) prepended to each word of >= 1 unit with probability r_I = Voynich's share of >= 2-unit words that begin with an I unit, the marker drawn with the relative frequencies of the Voynich I units at word start; final markers F1..Fm likewise appended with r_F and the F-unit frequencies. 30 seeds (7701-7730). The rule above is then run blind on the marked text. Pass per text: (a) every planted marker is in the derived sets in >= 90% of seeds, and (b) the median over seeds of |h2_cat(core of marked text) - h2_cat(unmarked text)| <= 0.15 bits. Also reported (not gated): h2_cat of the marked text before stripping, and of the unmarked text after the rule is run on it (native edge units, if any). If either text fails, Part B gives no Voynich verdict beyond "inconclusive".

**Contenders:** the same identify-and-strip run on every simulator setting (seed 0) and on every Part-A language corpus.

**Voynich decision.** Gap closure f = (h2_cat(Voynich cores) - h2_cat(Voynich)) / (h2_cat(latin_bede) - h2_cat(Voynich)), and the same with italian_dante. Using the smaller of the two:
- f >= 0.5: **the low h2 is mainly an edge effect**;
- 0.25 <= f < 0.5: **partly an edge effect**;
- f < 0.25: **cores stay low-entropy** (the low h2 is not an edge effect).
h2_in and the core null are reported beside it. The same f is reported for each contender.

## Part C: carving and transliteration robustness (#34, #36)

**Transliterations** (`ledger/sources/voynich_nu_transliterations/`, IVTFF): ZL3b-n (EVA, Zandbergen-Landini), RF1b-e (EVA, reference), GC2a-n (v101, Glen Claston), FG2a-n (FSG, First Study Group), CD2a-n (Currier / D'Imperio; covers only part of the book, flagged). Read with one parser: paragraph-text loci only (locus type `?P?`); inline comments and markers removed; `<->` and `<~>` become word breaks; `[a:b]` alternatives take the first reading; ligature braces removed; `.` and `,` (uncertain space) are both word breaks; `@NNN;` codes become one unit `@NNN`. A paragraph starts at a line containing `<%>` or whose locus type begins with `@`; RF1b has no `<%>` markers, so its paragraph starts are taken from ZL3b by locus. Lines on the same page and in the same paragraph are consecutive lines. Words containing an unreadable mark (`?`, `*`, `!` in EVA files; `?`, `*` in the others) are dropped from F1 and h2 streams; for C1 they are kept in the line but a break pair whose edge word contains one is skipped (as the `@` rule of round 51/70).

**Glyph alphabet of each:** EVA files: the round-44 tokenizer (lib10.MULTI greedy, `@NNN` single units). v101, FSG, Currier: one character = one unit (each is designed as its own glyph alphabet; v101 carves several EVA sequences into single symbols and EVA ch/sh differently, so its units are not comparable one-to-one with EVA's).

**EVA carvings** (on corpus 10b words, token field `w`; `@NNN` codes single units in all):
- E0 round-44 carving (MULTI: cth ckh tch pch fch dch sch ch sh qo) [baseline];
- E1 every letter its own unit (ch -> c h, qo -> q o, benches split);
- E2 round-8 S1: units {cth, ckh, cph, cfh, ch, sh}, all else single letters;
- E3 E0 with qo split into q o;
- E4 E0 plus i-runs merged (iii, ii as single units);
- E5 round-8 S3: S1 plus {iin, aiin, qo, eey}.
Greedy longest match left to right in every carving.

**Measures per transliteration and carving:**
- **C1** = round-70 S0 measures on the raw text: `scripts70/701_edge_stripped.py::run_corpus(tokens, "voynich", ops=["S0"])` (round-51 breaks and eligibility, within-page permutation null N = 2000, matched within-line reference 10 draws). **C1 holds** if the break G z < 2.0, the matched within-line G z >= 5, and break z / within z < 0.25. P and W are reported beside it (W is word-level and does not change with the carving).
- **C2** = one-glyph boundary F1 (10-fold mean) with the glyph-shuffle null (30 seeds). **C2 holds** if F1 >= 0.70, F1 >= F1_Bede + 0.30 (Bede from Part A), and null z >= 3.
- **h2** = h2_cat (round-1 definition). Reported against latin_bede and italian_dante (their own letters); "low h2 holds" if h2_cat <= h2_cat(latin_bede) - 0.5. This comparison crosses alphabets of different size and is descriptive.
- Parser check (must hold before the transliteration rows are read): ZL3b parsed here vs corpus 10b (both EVA, E0): |F1 difference| <= 0.03 and |h2 difference| <= 0.05. If it fails, the parser is fixed or the deviation is reported.

**Decision.** C1 (C2) is **robust** if it holds in every transliteration and every carving; **fragile** otherwise, naming where it fails.

## Outputs

`scripts74/741_boundary_f1.py` (Part A), `scripts74/742_cores.py` (Part B), `scripts74/743_carving.py` (Part C), `scripts74/744_verdict.py` (tables); shared code `scripts74/common74.py`. Results in `results74/` (new files only). Report `scripts74/REPORT74_BOUNDARY_CORES_CARVING.md`. CPU only, at most 3 processes, `nice -n 10`. No network calls.
