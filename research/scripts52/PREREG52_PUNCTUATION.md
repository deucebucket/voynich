> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 52 preregistration: are some glyphs or short words punctuation or tone-tag marks?

Written 2026-11-21, before any round-52 measurement. Refs #81 (the project owner's punctuation / tone-tag idea), #161 (round 25, symbol muting). Follows round 25 (`scripts25/REPORT25_SYMBOL_MUTING.md`). Deviations go in a dated "Deviations" section at the end of the report, never silently.

No decipherment is claimed and no meanings are assigned. "Punctuation-like" below means only "behaves like the real punctuation of the control texts on four structural signatures". It does not mean any Voynich glyph is a period, a comma or a tag.

## The project owner's words (verbatim, from #81)

> [project hypothesis, see Research Questions in the ledger]

Per the third quote, the test does not match known punctuation shapes or inventories. It decides by behaviour only.

## Why a new design

Round 25 muted one glyph at a time and scored the result by distance to the nearest language in a pool. Its positive control failed: in English, deleting ordinary letters moved the text nearer a pool language more than deleting a planted linker did. Lesson recorded there: use a statistic that does not depend on a language pool, such as word-structure restoration. Every signature below is computed from the text alone.

## Items

Each corpus is scored on two item families, ranked separately.

- **Word family:** every word type with at least 100 tokens. For Voynich also the standalone one-glyph words s, y, r, l, o even if under 100 (they are all at or above 139 in `voynich_running` 10b, so this rule does not bite).
- **Glyph family:** every unit (glyph) with at least 100 occurrences inside words, plus for Voynich one composite item **G-final**: word-final m or g (round 47's line-final class), removed only at word end.

**Removal of an item X** gives a stripped stream S_X and a set of junctions J_X:
- word item: delete every X token. A junction k (between S_X[k] and S_X[k+1]) is in J_X if at least one X stood between them.
- glyph item: delete every occurrence of X inside words (G-final: only a final m/g); words that become empty are dropped. A carrier word marks the junction after it if its first deleted occurrence lies in the second half of the word (index ≥ len/2), else the junction before it. An emptied word marks the junction where it stood.
- A junction is usable for word-pair statistics only if both sides are on the same page and no `brk` flag (lib10) lies between them in the original stream.

## Four signatures (higher = more punctuation-like)

1. **S1 boundary.** Mean of log2 enrichment of J_X among line-end junctions and among paragraph-end junctions: log2(((a + 0.5)/(n + 1)) / ((A + 0.5)/(N + 1))), where a of n junctions in J_X are line-end (paragraph-end) and A of N junctions overall. A junction is line-end if S_X[k] is the last remaining token of its line, paragraph-end if it is the last remaining token of its paragraph. (High-entropy transitions are measured by S2, not here.)
2. **S2 interruption.** Dependence between the words on either side of a junction. MI in bits between left and right word, vocabulary of S_X collapsed to its 100 commonest types plus OTHER, minus the mean MI of 5 permutations of the right side (bias correction). m = min(|J_X usable|, |other usable junctions|, 3000) pairs; MI_J = mean over 10 draws of m pairs from J_X; MI_base = mean over 10 draws of m pairs from the other usable junctions (the adjacent words of the stripped text). S2 = 1 − MI_J / MI_base. NA if m < 50.
3. **S3 restoration.**
   - glyph family (absorption): A_X = token share of non-empty stripped carriers whose stripped form is a type attested among non-carrier tokens. A_0 = the same share when, for each carrier, a random non-carrier token of the same unit length has one unit deleted at the same position class (first unit, last unit, or a random medial unit, by the carrier's first deleted occurrence) and the result is checked against the non-carrier types (5 draws, mean). S3 = A_X − A_0.
   - word family (line restoration): lines containing X ("X-lines") against lines without X ("free lines"), both ≥ 30 lines, else NA. Five statistics per group: mean word length in units; word-length distribution (lengths 1..9, 10+); type/token ratio on m = min(2000, tokens of either group) sampled tokens (10 draws); within-line repeat share (tokens whose type occurred earlier in the same line); unit h2 (`lib10.H2`, with word boundaries). Δ_s before = |stat(X-lines) − stat(free lines)| (Jensen-Shannon divergence for the distribution); Δ_s after = the same with X removed from the X-lines. σ_s = sd of Δ_s over 10 random splits of all lines into groups of the same sizes. S3 = 1 − Σ_s Δ_s,after/σ_s ÷ Σ_s Δ_s,before/σ_s.
4. **S4 rhythm.** Gaps between consecutive junctions of J_X in junction-index units over the whole stream. p = |J_X| / N. S4 = 1 − CV(gaps) / sqrt(1 − p) (a geometric placement at rate p has CV ≈ sqrt(1 − p), so S4 ≈ 0 for random placement, > 0 for regular spacing). NA if fewer than 20 gaps.

**Combined score:** within each family, each signature is converted to a rank percentile (best = 1); the combined score is the mean percentile over the signatures that are not NA. Items are ranked by the combined score. Per-signature ranks are reported too.

## Controls

All controls are laid out like Voynich: words are wrapped into lines of the Voynich line widths (units plus one per space, scaled by the ratio of mean word lengths; Voynich pages in a seeded random order; a natural paragraph always starts a new line; pages follow the Voynich lines-per-page sequence). Line ends are therefore unrelated to the text; paragraph ends are the natural ones.

**Positive controls (real punctuation, 30 seeds).** Texts rebuilt from the raw downloads with punctuation kept: Bede (`data/bede{1..5}.html`, the round-10 cleaning `latin_plain`, verse runs dropped; paragraphs = HTML paragraphs, pages = chapters), Dante (`data/dante.txt`, the round-10 cleaning; paragraph = stanza, page = canto). Marks kept: `. , ; : ? !`. Seed s = a page-block bootstrap (natural pages drawn with replacement, seed 52000 + s) until 35,070 words (the Voynich running token count, punctuation not counted), then the Voynich-width layout (layout seed 52100 + s). Two encodings of the same excerpt:
- **standalone:** each mark is its own token with one pseudo-unit (`P.`, `P,`, ...);
- **attached:** each mark is a pseudo-unit appended to the preceding word (a mark with no preceding word in its paragraph is dropped).

Supplementary (reported, not part of the gate): Clementine Vulgate psalms (`data20/raw/psalms_index.txt`, 1592 edition, verse numbers removed; page = paragraph = psalm), same two encodings. It is the nearest available text to medieval liturgical pointing; no transcription with punctus / virgula / punctus elevatus tokens exists locally.

**Gate (decided before Voynich).** For each of the four conditions Bede-standalone, Bede-attached, Dante-standalone, Dante-attached, over 30 seeds:
- **sensitivity:** in ≥ 90% of seeds the best-ranked punctuation item (marks with ≥ 100 occurrences in that seed; they are word items when standalone, glyph items when attached) is in the top 3 of its family by combined score;
- **specificity:** no real letter or word is in the top 3 of its family in ≥ 90% of seeds.

**Amendment A1 (2026-11-21, after merge of the prereg, before any measurement or code run).** The specificity rule above cannot be met when a condition has fewer than 3 punctuation items with ≥ 100 occurrences: the remaining top-3 slots must then hold real items, and a stable ranking would put the same real item there in every seed. Replaced by: in the family where the punctuation is ranked, no real letter or word is in the top k_P in ≥ 90% of seeds, where k_P = the number of punctuation items with ≥ 100 occurrences in the seed (median over seeds), capped at 3. In words: no real item stably takes a slot the punctuation alone could fill. "Its family" means the family in which the punctuation is ranked (word family when standalone, glyph family when attached); the other family contains no punctuation and is not part of the gate.
All four conditions must pass. If any fails, Voynich is not scored, no Voynich number is reported, and the round reports the failed control only (round-25 rule). Per-signature recovery rates (punctuation in the top 3 by that signature alone) are reported for every condition.

**Negative controls (scored with the same pipeline after the gate).** The round-23 Timm-style fake on the Voynich skeleton (`sf23.nulls.timm_tokens`, seed 52), within-page shuffled Voynich (`lib10.shuffle_tokens(..., "within_page", 20261117)`), and Bede and Dante with punctuation removed (seed 0 excerpt). They have no punctuation, so any item they certify is a false positive.

## Certification (shuffle control)

For each item, a **relocation null** (30 seeds, seed 52500 + s): J_X is replaced by the same number of junctions drawn at random within each page (same count per page) of the same stripped stream. This places X at random positions with everything else fixed. S1, S2 and S4 are recomputed; z = (obs − null mean)/null sd, one-sided p from the normal; Holm over all items × {S1, S2, S4} of the corpus at α = 0.05. S3 is not order-dependent and has no shuffle null; it enters the ranking only.

An item is **certified punctuation-like** only if (i) it is in the top 3 of its family by combined score, (ii) at least two of S1, S2, S4 are significant after Holm in the punctuation direction, and (iii) the negative controls certify nothing in that family (if Timm or shuffled Voynich certify any item of a family, no Voynich item of that family can be certified; depunctuated Bede/Dante certifications are reported as the sentence-boundary limit, see below). Every other Voynich top-3 item is reported as a **candidate, not certified**. Certification rates of the true punctuation in the positive-control seeds are reported (relocation nulls computed for the top-3 items and the punctuation items of each seed).

## Voynich

`lib10.load_corpus("voynich_running", version="10b")` (35,070 tokens), real lines and paragraphs (`par`). Report per family: the full ranking with S1-S4 and the combined score; top-3; z and Holm-adjusted p for every item; certified items. Specific report lines for the items named in the brief: standalone s, y, r, l, o; daiin; G-final.

## Outputs

`scripts52/` (`common52.py`, `521_controls.py` gate, `522_score.py` Voynich and negatives), `results52/` (`pc_gate.json`, `voynich.json`, `negatives.json`, `run_log.txt`), report `scripts52/REPORT52_PUNCTUATION.md` with the verdict first. CPU only, at most 4 workers.

## Known limits (stated before running)

- A sentence-final or clause-initial word (Latin `est`, `autem`) is partly punctuation-like on S1, S2 and S4 because sentence boundaries follow or precede it. The depunctuated controls measure how far this goes.
- Wrapping to Voynich widths removes any line-end tendency the controls' marks might have; S1 in the controls rests on paragraph ends. Voynich has real line ends, so S1 can be larger there for reasons unrelated to punctuation (round 47: line-final m/g).
- The psalm control's punctuation is an early-modern edition, not scribal pointing.
- Passing the gate shows the signatures recover known punctuation in two languages; it does not show they would recover a private tag system with a different distribution (the project owner's /s idea). A tag that sits inside words without breaking word-to-word dependence would not be found.

## Amendment A2 (2026-11-21, before the gate run)

A debugging run of the code on one positive-control excerpt (Bede seed 0, both encodings) showed that S2 as written is numerically broken: the plug-in MI of a 101 x 101 table has a bias of about K²/(2m ln 2) ≈ 2.4 bits at m = 3,000 pairs (more at smaller m), far above the dependence being measured (tenths of a bit), and the ratio 1 − MI_J/MI_base explodes when the corrected MI_base is near 0 (observed S2 values from −11 to +82). Fix, applied to every corpus: vocabulary collapsed to the **20** commonest types of S_X plus OTHER, and **S2 = MI_base − MI_J** in bits (both permutation-corrected as before, same draws and m). Nothing else is changed. The debugging run is disclosed here because it showed the seed-0 Bede rankings; no threshold, item rule or other signature was altered after it.
