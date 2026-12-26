# Round 80 preregistration: line-lag overlap, verse or parallel entries vs a line-composed generator (issue #324)

Written 2026-11-21 and merged before any round-80 statistic is computed. Source: review 2 proposal 1 (`review/REVIEW_69_79.md` section 5, test 1; `review/parts69/PART_A_line_grammar_70_72_73_79.md` section 6.3). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls. "Verse-like" or "entry-like" below names a statistical profile, not a genre claim about the manuscript.

## Why

Closed lines (C1 / K42) survived round 70, but round 79 showed natural verse is closed the same way (Tang poems W z -0.3 at the break against +37.7 inside the line; Truyện Kiều +1.7 against +67.3). C1 therefore no longer separates review rank 1 (a line-composed slot or table generator, lines independent given the section pool) from rank 2 (line-bounded text, verse or parallel entries, under an encoding). The two predict different things about **neighbouring lines**: in verse and in many entry texts, line n and line n+k share structure (rhyme slots, parallelism, repeated frames, meter, vocabulary echo), and that sharing depends on k (adjacent, or periodic at the stanza or couplet length). A generator that draws each line independently from a section pool shares only what the page or section pool shares, so after removing the page baseline its lag profile is flat. A generator that copies from the previous few lines (round 47 `gsc`) gives a monotone decay from lag 1.

Known before this file (disclosure): round 51 C3 (copy within 3 lines, z +2.2), round 70 C3 (Voynich lines reordered within paragraph pass the closure test at 3 of 30 seeds), round 79's lines table, round 53's simulator results. For this file I computed only descriptive counts on Voynich (4,130 paragraph lines in corpus 10b; section x Currier line counts; paragraph-length histogram) and checked that the control files load. No overlap, lag or periodicity statistic has been computed on any text.

## Texts

Every text is a sequence of lines, each line a list of words, each word a list of units (EVA glyphs for Voynich, letters for the controls, tone units where the source writes them). Each line carries a page id and a paragraph id. Texts are capped at the first 4,130 lines (Voynich's paragraph-line count).

**Generic layout rule** for controls with no usable natural paragraphs (median < 4 lines): paragraphs of 6 consecutive lines, pages of 24 lines (4 paragraphs), counted from the start of the text (Dante: from the start of each canto).

**Voynich.** `voynich_running`, corpus 10b (`lib10.load_corpus("voynich_running", version="10b")`), paragraph text only; page = folio side, paragraph = `par`. Bifolium = Zandbergen header Q + B (`common42.zl_headers`, as round 77).

**Verse (positive controls; prediction: lag-structured).**
- `tang`: Tang poems in pinyin with tone units (`data79/lines/tang_pinyin.json`, round 79 build), paragraph = poem, pages packed with whole poems until >= 20 lines.
- `kieu`: Truyện Kiều, viet_tone form (`data79/lines/kieu_viet_tone.json`), lục bát couplets; generic layout (6-line paragraphs keep the 6/8 parity).
- `dante`: Divina Commedia, natural verse lines (`italian_dante`, `nln`/`npg` fields of `corpora10b.json`); generic layout per canto (6 lines = two terzine).
- `hymns`: Latin hymns (`data20/genres20.json` `hymns`, natural lines), paragraph = the source's paragraph starts (stanzas) if median >= 4 lines, else generic layout; page = hymn page of the source.

**Parallel entries (prediction per #324: lag-structured; see "What entries can and cannot show").**
- `litany`: `data20` `litany_all`, natural lines (responses, invocations), generic layout.
- `inventories`: round 63 `richmond_inventories` (one entry per line), generic layout.
- `accounts`: round 63 `durham_accounts`, first 4,130 entries, generic layout.
- `price_lists`: round 63 `tariff_1550`, `rome_rates_1673`, `music_catalogue_1691`, `tcp_tables` concatenated, `item`/`row` units only (heads dropped), one entry per line, generic layout.
- `herbal_entries`: round 63 `herball_1552` + `compleat_herbal_1694` + `gerard_1633` (in that order), `p` units; each entry cut into lines of 8 words (Voynich mean 8.4), paragraph = entry, pages of >= 20 lines of whole entries. Reported as "entries in running text"; not in the gate.
- `psalms` (reported only): `data20` `psalms`, verse = line, paragraph = psalm, page = psalm.

**Prose (negative or decay controls).**
- `bede`: `latin_bede` on the Voynich 10b skeleton (pseudo segmentation: same pages, lines and paragraphs as Voynich, words in text order).
- `pliny`, `herbarium`: round 51 real-line texts (`common51.control("pliny_la")`, `"herbarium_de"`), their own lines, blank-line paragraphs, 40-line pages.

**Generators (closed-line; prediction: not lag-structured).** All on the Voynich 10b skeleton with Voynich's page and paragraph ids:
- `LG_grille`, `LG_gscL` (round 53: each line generated independently; gscL copies only within the current line), seeds 0, 1, 2 each. Prediction: flat.
- `LG_gsc3` (round 53, copies from the previous 3 lines), seed 0. Prediction: monotone decay, no periodic component.
- `grille_cell_EO` (round 47), seed 0. Prediction: flat or decay.
- `timm` (round 51 `common51.control("timm")`). Prediction: decay (copy-and-vary).

**Negative control.** `shuffled`: Voynich with tokens shuffled within page (`common51.control("shuffled")`). Prediction: flat.

**Planted positive control (power at Voynich's own sizes).** `plant2_voynich`: real Voynich lines; in each paragraph, for every line n >= 3 with an interior word, with probability 0.15 one interior word (uniform) is replaced by an interior word (uniform) of line n-2; seed 8002. `plant2_grille`: the same on `LG_grille` seed 0. Prediction: lag-structured (NM and PER_2 on LEX/ED1).

## Pair measures (line A = line n, line B = line n+k, same paragraph)

Interior words = all words except the first and the last (lines with < 3 words have no interior). Stop list = the 10 most frequent word types of that text (removed from LEX and ED1 only).
1. **LEX**: number of word types shared by the interior of A and of B, stop list removed.
2. **ED1**: number of (type in A-interior, type in B-interior) pairs at unit edit distance exactly 1 (Levenshtein over units, non-identical), stop list removed.
3. **GLY**: cosine between the unit-count vectors of A's and B's interior words.
4. **RHY** (end slot): 1 if the last words of A and B end in the same two units (whole word if 1 unit), else 0.
5. **FST** (start slot): 1 if the first words of A and B begin with the same two units, else 0.
6. **LEN**: minus the absolute difference of the two lines' word counts (higher = more alike).

For each measure m and lag k = 1..10: O_m(k) = mean of the pair score over all pairs at lag k within a paragraph. A lag is **usable** if it has >= 30 pairs; K = the largest usable lag (<= 10).

## Nulls

- **Primary: page, position-stratified.** Within each page, line contents are permuted among line positions of the same class (paragraph-first, paragraph-last, paragraph-middle, single-line paragraph); positions, paragraph ids and line lengths per position class stay. This keeps the page baseline and position effects (first-line gallows, short last lines) in the null and removes only the order of lines. 200 seeds (8001 + seed index in a numpy Generator). For each statistic: null mean, sd, z = (obs - mean) / sd, ratio obs / mean where meaningful, one-sided empirical p = (1 + #null >= obs) / 201 reported next to z.
- **Secondary: bifolium, position-stratified** (Voynich, its cells, generators, shuffled and planted on the Voynich skeleton; for other texts consecutive page pairs). Same rule with bifolium in place of page. Reported; enters the verdict only as a robustness check (below).
- **Tertiary (reported): page, unstratified.**

## Statistics per text and measure

- **L1** = O(1), **L2** = O(2): z against the null.
- **NM** (non-monotone at lag 2) = O(2) - O(1).
- **PER_p**, p = 2, 3, 4 (only when K >= 2p): mean of O(k) over usable k that are multiples of p minus the mean of O(k) over the other usable k <= K. Under monotone decay PER_p is <= 0 (the multiples sit later on average); a positive z means excess at the period.
- **Lag profile figure**: z_m(k), k = 1..K, per text (`results80/lag.png`).

## Classification of a text (applied identically to every text)

Family per text: 6 measures x {NM, PER_2, PER_3, PER_4} (tests not defined at that K are dropped) = the **periodic family**; 6 measures x {L1} = the **adjacency family**. Holm at alpha = 0.01 one-sided within each family, using the normal p of z (the empirical p floor 1/201 is reported, not used for Holm).
- **LAG-STRUCTURED (periodic)**: at least one periodic-family test passes Holm.
- **ADJACENT (decay)**: not periodic; at least one adjacency test passes Holm.
- **FLAT**: neither.

## Instrument gate (checked before any Voynich number is read)

G1. At least 3 of 4 verse texts (tang, kieu, dante, hymns) are LAG-STRUCTURED at full size.
G2. None of LG_grille seeds 0-2 and LG_gscL seeds 0-2 is LAG-STRUCTURED; LG_gsc3 is not LAG-STRUCTURED.
G3. `shuffled` is FLAT.
G4. `plant2_voynich` is LAG-STRUCTURED, with a planted test (LEX or ED1, NM or PER_2) among the passing tests.
If any of G1-G4 fails the verdict is **inconclusive (instrument)** and the Voynich numbers are reported as descriptive only.

**Power at Voynich's sizes.** Each verse text, `bede`, `LG_grille` seed 0 and `plant2_voynich` is also cut into contiguous blocks of 400 lines (up to 8 disjoint blocks from the start; for skeleton texts, blocks of whole pages totalling >= 400 lines) and classified per block with the same rule. Reported: share of blocks LAG-STRUCTURED. A Voynich cell is **powered** if it has >= 400 lines and the verse block rate is >= 0.75 for at least 3 of 4 verse texts; otherwise its FLAT result is labelled "underpowered" and not interpreted as absence.

## Voynich

Units: the full corpus, and section x Currier cells with >= 190 lines: herbal A (1,225 lines), stars B (1,084), biological B (745), herbal B (377), pharmaceutical A (224), text-only B (198). Cells are subsets of whole paragraphs (paragraph's first-line section and Currier); nulls are within page within the cell. Each unit is classified with the rule above. For the Voynich verdict a single Holm family runs over all 7 units' periodic tests (7 x up to 24) and a second over all 7 units' adjacency tests (7 x 6), alpha 0.01 one-sided.

## Decision rule (rank 1 vs rank 2)

Let the gate pass.
- **V-PER**: the full corpus or any cell is LAG-STRUCTURED under the Voynich-wide Holm family, and the same test has z >= +2 under the bifolium null. Verdict: "Voynich lines carry lag structure like verse or entries; a line-independent generator (rank 1 as built in rounds 47/53) is contradicted unless it adds a periodic rule; rank 2 gains a met prediction."
- **V-ADJ**: not V-PER; full corpus or any cell ADJACENT under the Voynich-wide family (bifolium z >= +2 on the same test). Verdict: "Neighbouring lines are coupled but not periodic. 'Independent lines' is falsified; compatible with a drifting-pool or copy generator (gsc3-like) and with prose-like or decaying entry text; verse-like periodic composition is not supported. Rank 1 vs rank 2 is not decided by this test except that the verse form of rank 2 loses support."
- **V-FLAT**: neither, and the full corpus is powered. Verdict: "No line-lag structure beyond the page; supports independent lines (rank 1) and contradicts verse-like or adjacent-entry composition at the measured sizes." Cells that are not powered are reported as underpowered.
Effect sizes are compared with the controls: the Voynich lag-1 and lag-2 z for LEX/ED1/RHY are placed against LG_gsc3, LG_grille, timm, bede and the verse texts at matched line counts (block results).

## What entries can and cannot show

Entry texts often repeat a frame on every line (litany responses, "item ... s d"). A frame shared by every line of the page is page-level and is removed by the page null; it gives a flat profile. Entry order (alphabetical lists, topic runs) gives adjacent decay, which a drifting-pool generator also gives. So entries are predicted LAG-STRUCTURED only where they alternate or repeat in fixed groups (litany versicle/response). The gate uses verse only. If the entry texts are ADJACENT or FLAT, the report states that this test separates verse from generators but cannot separate entries from a drifting-pool generator.

## Outputs

`scripts80/800_build.py` (texts -> `results80/texts_manifest.json`), `scripts80/801_lag.py` (measures, nulls, classification -> `results80/controls.json`, `results80/voynich.json`, `results80/blocks.json`), `scripts80/802_report.py` (tables, gate, verdict, figure -> `results80/tables.md`, `results80/verdict.json`, `results80/lag.png`). CPU only, <= 3 processes, `nice -n 10`. Report: `scripts80/REPORT80_LINE_LAG.md`.
