# Round 70 preregistration: carry-over across the line break after stripping the line edges (issue #288)

Written 2026-11-21 and merged before any round-70 number is computed. Refs #288 (review proposal 1, `review/REVIEW_37_68.md` section 5 test 1; longer specs `review/parts/PART_A_*.md` section 5 item 1 and `review/parts/PART_B_*.md` section 5 T2). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

The strongest current finding is that Voynich lines are closed units: the last glyph of a line does not predict the first glyph of the next line (round 51 A3 C1 z +0.0 at n 3,283, against a within-line z of +160; round 53 Y1). The review reproduced it at equal power (break z +0.1, interior junctions +34) and found interior features also null (penultimate unit of the last word vs second unit of the first word: break -0.3, interior +11.7; first unit vs first unit: +0.2 vs +8.9).

The hypothesis to falsify is this: the closure is produced by the line-edge rules (line-initial prefixes s/d/t/o/sh, the line-final m/g marker, first-glyph alternation between lines) overwriting or decorating the edge glyphs of text that really runs on from line to line. If so, removing the edge features should bring the cross-break dependence back, at roughly the size seen inside lines.

Known before this file (disclosure): the round-51 A3 numbers for every corpus (Voynich +0.0, Bede on the skeleton +6.6, Dante on the skeleton +29.9, Herbarium +5.3, Pittura +5.7, Coloquios +4.4, Pliny +41.7, shuffled Voynich +2.3, all raw last-unit -> first-unit MI z), the round-53 FIT tables (`results53/fit.json`), and the review's two spot-check numbers above. No edge-stripped statistic has been computed by the author of this round.

## Data

- **Voynich**: `lib10.load_corpus("voynich_running", version="10b")` via `scripts51/common51.py::voynich()`, 35,070 tokens, units `u`.
- **Lines, eligible lines, breaks**: exactly round 51 (`common51.eligible_lines`, `common51.breaks`): consecutive lines in the same paragraph and page, both paragraph text, second line eligible (at least 3 words, not paragraph-initial, no `@` unit in its first word), previous line's last word without `@`.
- **Cells**: section x Currier of the previous line's last token. Tested cells are those with at least 150 breaks; smaller cells are reported, not tested.
- **Section-stratified FIT / EVAL split** (pages): each page gets the section x Currier cell held by most of its tokens; within each cell pages are taken in corpus order and assigned alternately FIT, EVAL, FIT, ... (first page FIT). FIT is used only to calibrate the synthetic edge rules for the prose positive control (below). EVAL is used for the replication check of any Voynich carry-over.

## The pairs and the stripping operations

Every break gives a pair (prev, next) = (words of the previous line, words of the next line). Every within-line junction at position k of a line w_1..w_n gives the same kind of pair (prev = w_1..w_k, next = w_k+1..w_n). One transform turns a pair into two words (A*, B*); the same transform is applied to breaks and to within-line junctions.

Edge sets. Voynich: prefix set PFX = {s, d, t, o, sh}; marker set MRK = {m, g}. Prose with synthetic edge rules: PFX_P = {s, d, t, o, h}; MRK_P = {M, G} (separate marker symbols, see below). Prose without rules is stripped with PFX_P / MRK_P as well.

| op | A* | B* |
|---|---|---|
| S0 raw | last word of prev | first word of next |
| Sa prefix stripped | last word of prev | first word of next with its first unit removed if that unit is in PFX and the word has at least 2 units |
| Sb ending stripped | last word of prev with its last unit removed if that unit is in MRK and the word has at least 2 units | first word of next |
| Sb2 marker word dropped | if the last word of prev ends in a MRK unit, the word before it (pair skipped if there is none), else the last word | first word of next |
| Sc both | as Sb | as Sa |
| Sd edge words dropped | second-to-last word of prev | second word of next |

Within lines, Sd uses junctions with at least 2 words on each side (word i vs word i+3 of the line), and Sb2 uses junctions with at least 2 words before it when it needs them.

## Measures (one statistic per pair set)

- **G** glyph: MI(last unit of A*, first unit of B*) (`511_lineinit.mi`, log2), as round 51 C1.
- **P** interior glyph: MI(penultimate unit of A*, second unit of B*); a one-unit word gives "_".
- **W** word association: share of pairs (A*, B*) that are attested, i.e. occur as the transformed pair of at least one within-line junction on another page (leave-page-out; the attested table is built from all within-line junctions of the corpus with the same transform, minus the page's own).

**Null** (as round 51 A3): B* permuted among the pairs of the same page, A* fixed. One-sided upper p = (1 + #null >= obs) / (N + 1). Reported for every test: obs, null mean, null sd, z, ratio, p. Voynich and natural prose: N = 2,000 permutations (seed 7001). Seeded controls: N = 300 permutations per seed and the Gaussian p = 1 - Phi(z) (resolution), 30 seeds.

**Matched within-line reference.** For each page, as many within-line junctions as the page has usable break pairs are drawn at random (without replacement, valid for the transform) and the same statistic and same within-page null are computed; 10 draws (seeds 7010-7019), mean and sd of z reported. This is the size dependence should return to if the text runs on.

**Family.** The 15 stripped tests (Sa, Sb, Sb2, Sc, Sd x G, P, W) per corpus; Holm over the 15. S0 x G, P, W reported beside them, not in the family.

## Controls

**C1 natural prose (instrument check, raw carry-over must be seen).** Latin Bede and Italian Dante on the Voynich skeleton (`common51.control("latin_bede" / "italian_dante")`, running text laid across the skeleton's lines), and texts with their own real line breaks (`common51.real_text`): German *Herbarium* (1485 print), Italian *Della Pittura*, Latin Pliny (truncated to the first pages that give at least 3,283 breaks, so n matches Voynich), Portuguese *Coloquios dos simples* (n 419, reported only). The five main texts (Bede, Dante, Herbarium, Pittura, Pliny-3283) must each show at least one Holm-significant positive test on S0 x {G, P, W} (Holm over those 3). The instrument passes if 4 of 5 do.

**C2 positive control: prose with Voynich-like edge rules (masking and recovery).** Each of the six prose texts gets synthetic edge rules on every line, with rates calibrated on the Voynich FIT half, 30 seeds (7100-7129):
- LS (line start; lines that are not paragraph-initial): with probability r_ls the first word is changed: half the time a prefix letter is prepended, half the time its first letter is overwritten. The letter is drawn from PFX_P with weights equal to the Voynich FIT shares of line-initial words beginning with s, d, t, o, sh (at least 2 units). r_ls = total-variation distance between the first-unit distributions of line-first words of eligible lines and line-middle words, Voynich FIT.
- LE (line end, every line): with probability r_le the last word is changed: half the time a marker is appended, half the time its last letter is overwritten; marker M or G with the Voynich FIT ratio of line-final m to g. r_le = total-variation distance between the last-unit distributions of line-final and line-middle words, Voynich FIT (round-47 eligible lines as in `common53.fit_tables`).
- ALT (first-glyph alternation): after LS, if the first unit of a non-paragraph-initial line equals the first unit of the previous line of the paragraph, with probability a = max(0, 1 - Y6_FIT) (Y6 = round-51 lag-1 same-first-glyph obs/null on Voynich FIT) a prefix letter from PFX_P different from that unit is prepended.
- Markers are separate symbols (M, G) because Voynich m/g sit mostly at line end (70.8% of m/g tokens are line-final); prefixes are ordinary letters because s/d/t/o/sh are ordinary Voynich glyphs, so stripping removes natural initials too, in prose as in Voynich.

Pass criteria, per main text (median over seeds): **masking** = S0 G z with rules is at most half the natural S0 G z; **recovery** = in at least 80% of seeds at least one of the 15 stripped tests is Holm-significant positive. C2 passes if 4 of the 5 main texts pass both. Overwrites destroy information by design (as an edge rewrite would), so recovery is expected mainly through Sa/Sc (prefix removal), P (interior units) and W (stems).

**C3 negative control: closed-line Voynich** (stripping must not create carry-over). Voynich with the non-first lines of each paragraph put in random order (each line's words and all within-line structure, including every edge feature, kept; 30 seeds 7200-7229). Pass: at most 10% of seeds have any Holm-significant positive stripped test, and the median z of every test is within +-1.

**C4 negative control: closed-line prose generator.** Each skeleton line of the Bede-skeleton corpus is refilled with a contiguous run of natural Bede words of the same length from a random offset (so lines are prose inside but independent of each other), then the C2 edge rules are applied (30 seeds 7300-7329). Same pass rule as C3.

**C5 negative control: shuffled Voynich** (words shuffled within page, `lib10.shuffle_tokens(..., "within_page", seed)`, 30 seeds 7400-7429). Same pass rule as C3.

If C1 or C2 fails, no Voynich verdict is drawn beyond "inconclusive (the stripping cannot recover a masked carry-over even in prose)". If C3, C4 or C5 fails, the failing operation/measure is dropped from the verdict and named.

## Voynich tests and decision rule

Voynich full corpus: the 15 stripped tests, Holm over 15. EVAL half: the same 15 tests (replication). Per cell (section x Currier, n >= 150): the same 15 tests; Holm over all tested cells x 15.

- **Closed lines falsified** if at least one stripped test is Holm-significant positive on the full corpus, has z >= 2 on EVAL, and its break z is at least 0.25 of the matched within-line z for the same op and measure.
- **Weak carry-over** (closure qualified) if a test is Holm-significant positive and replicates on EVAL, but its break z is below 0.25 of the matched within-line z.
- **Closure holds** otherwise. A cell with a Holm-significant positive test (over cells x 15) is reported as a cell exception, with its EVAL z.

The ratio break z / matched within-line z is also reported for the natural prose (what running text gives).

## Outputs

`scripts70/701_edge_stripped.py` (library and Voynich), `scripts70/702_controls.py`, `scripts70/703_verdict.py`; results in `results70/` (new files only). CPU only, at most 4 processes, `nice -n 10`. No network calls.
