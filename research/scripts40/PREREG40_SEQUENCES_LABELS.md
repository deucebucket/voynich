> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 40 preregistration: key-like sequences (#170) and label reuse across sections (#165, #106)

Written and merged before any computation. Numbers against nulls and controls; no meaning is assigned to any glyph or word. Data: ZL transliteration (`ledger/sources/voynich_nu_transliterations/ZL3b-n.txt`), parsed with the round-18 parser (`scripts18/180_label_tests.py`; alternatives take reading 1; uncertain tokens containing `?`, `!`, `*` dropped from Part B, kept as their own symbol `?` in Part A). Single process, numpy only, fixed seeds. CPU only.

## Owner's words (verbatim from the issues)

Part A, #170 (the project owner, f76r left margin): [project hypothesis, see Research Questions in the ledger]

Part B, #165 (the project owner, f102v): [project hypothesis, see Research Questions in the ledger] Issue context: label `sachy` (root, once in the book), `okeos` (box; 12 occurrences), `otory`, `okody`; lead: "a pharma label that is also a zodiac-figure label (okeos). Test with the label-reuse statistics vs chance (labels' shared vocabulary between pharma and zodiac against a shuffled-label null)." #106 (the project owner): [project hypothesis, see Research Questions in the ledger]

Prior (round 18, #106): the 19 shared biological/pharmaceutical labels are not above a re-split null (z +0.03). Round 40 repeats this with the pharmaceutical-vs-zodiac comparison, one-glyph variants, a panel-level null, and a planted positive control.

## Part A: sequences

Sequences (ordered glyph lists, EVA glyph units, `@NNN` kept as one symbol):

- **R3**: f57v ring 3 (ZL line 3), one 18-symbol repeat: o l d r v x k m f @169 v t r @170 @171 y c @172 (repeat 2). Sensitivity: the p-variant (slot 9 = p, repeats 3-4) and the four repeats compared with each other (consistency).
- **F66**: f66r single-symbol column, ZL lines 16-49 (34 symbols). Second version **F66s** with the shape classes of `results28/f66r_column_shapes.json`: gallows glyphs get their shape string (f hook, f bar, t, p) as the symbol; `?` entries keep `?`.
- **F49**: f49v left margin, ZL L0 lines in order (26 symbols; arabic numerals 1-5 are not in ZL).
- **F76**: f76r: s d q s o l k r s.
- **F75**: f75v L0 lines 2,4,6,8,9,11: s l l o r s.
- **F1r**: f1r margin key: ZL describes it as the Roman alphabet (a,b,c,... in Latin letters), not Voynich glyphs, and gives no transcription lines. Not testable here; stated as not done. (It is used only as a reference for what an alphabet-order key would look like in the positive control.)

**A1 pairwise shared order.** For each of the 10 pairs among R3, F66, F49, F76, F75: observed longest common subsequence (LCS) and, as second statistic, the concordance (Kendall tau-a) of first-occurrence order over symbols shared by both sequences (needs at least 3 shared symbols). Null: each sequence independently permuted (same composition), N = 20,000 shuffles; p = (1 + #null >= obs)/(N+1) for LCS (upper tail) and for tau. Family: 10 pairs, Bonferroni bar p < 0.005 per pair; also the max-over-pairs statistic (max z of LCS across the 10 pairs) against the same statistic in the shuffles, for a single family-wise p. Sub-claims by the project owner (f76r/f75v shared s...o...r s) are the F76/F75 pair.
**A2 alphabet-order.** For each of F66, F49, F76, F75: (i) strict test, is the sequence (with repeats collapsed to first occurrence) a subsequence of the ring order R3 (cyclic: ring doubled)? Reported yes/no with the symbols outside the ring named; (ii) the LCS with the doubled ring order, normalised by sequence length, p vs same-composition shuffles (N = 20,000). Both are tested for the ring in forward order only (reverse order not tested, so no extra multiplicity).
**A3 which lines are marked** (F49, F76, F75 only; F66 has no row pairing in ZL; R3 is a ring). The marker is taken to stand beside the NEXT text line (ZL `P` locus) after its own line (primary; in F49 every marker precedes its line); the PREVIOUS text line is secondary. Statistics: (i) number of markers equal to the first glyph unit of the marked line's first word; (ii) number of markers that occur anywhere in the first word; (iii) fraction of marked lines that are paragraph-initial (`%` line, a ZL paragraph start); (iv) for F76/F75: sd of the gaps between marked line numbers (regularity). Nulls (N = 20,000): random-lines null, k lines drawn without replacement from all text lines of the page (for (i),(ii),(iii)) and from the span first-to-last marked line (for (iv)); shuffled-marker null, same marked lines with the marker glyphs permuted (for (i),(ii)). F49 has all lines marked, so only the shuffled-marker null applies. Bonferroni over the 3 pages x 2 statistics (i,ii) x primary only: bar p < 0.008.

**Controls for A.**
- *Positive control, planted alphabet.* An 18-symbol ordered alphabet; five sequences with the same lengths and compositions-class as the real ones are drawn as ordered subsequences of the alphabet (symbol kept with probability 0.6, then 10 percent substituted by random symbols; long ones cycle through the alphabet in order), 200 replicates; the A1 LCS test must reject (p < 0.005) for at least 80 percent of planted pairs.
- *Negative control A*, 200 replicates of five independent sequences drawn iid from the pooled real glyph frequencies, same lengths: the fraction of pairs with p < 0.05 must be within [0.02, 0.09], and the max-statistic family p < 0.05 in at most 9 percent.
- *Negative control B*, real margin sequences against the first 100 glyphs of the main text of the same pages (shuffle order): expected LCS at null level.
- *Control texts* (Bede, Dante) are not meaningful for margin sequences; stated rather than faked.

## Part B: label reuse across sections

Labels = ZL `L` loci tokens (round-18 definition), sections by folio number (zodiac 67-73, biological 75-84, pharmaceutical 87-102, other everything else), uncertain words dropped, types and tokens both reported. Panel = a transcription unit (`f102v2`).

- **B1 exact overlap.** For pharmaceutical (P) against each other section X in {zodiac Z, biological B, other O} and against Z+B pooled: the number of shared label types, and the Jaccard index of type sets.
- **B2 one-glyph-variant overlap.** Edit distance <= 1 over glyph units (ins/del/sub), both ways: the number of P label types with at least one type in X at distance exactly 1 and none at distance 0 ("variant only"), and the number with distance <= 1 ("exact or variant").
- **Null (primary): panel-level section shuffle.** The vector of panel->section assignments is permuted among all label panels (the number of panels per section is preserved; within-panel clustering of repeated words is preserved; word length and frequency structure preserved because the same labels are reused). 20,000 permutations. The statistic is recomputed for the permuted sections: Jaccard(P, Z+B), Jaccard(P, Z), Jaccard(P, B), Jaccard(P, O) and the variant counts. p upper-tail. Differential claim "P shares more with Z/B than with other sections" is the difference Jaccard(P,Z+B) - Jaccard(P,O) with its own permutation p. Secondary null: token-level re-split (round 18 style), 5,000 permutations, for comparison with round 18.
- **Primary tests (bar p < 0.01 each, 3 tests):** Jaccard(P, Z+B) exact, same with variants (distance <= 1), and the differential vs O. Jaccard(P,Z) and (P,B) separately are secondary.
- **Word list**: all exact shared P-Z and P-B types with their counts and panels; specific words okeos, otory, okody, otaly, okor, darary, sachy with every section/panel in which they occur as a label and as a running-text word.
- **Controls for B.** *Positive:* plant a shared vocabulary by replacing 15 percent (and 5 percent) of the P label tokens with draws from the Z label types, 200 replicates, the primary test must reject (p < 0.01) in at least 80 percent at 15 percent and the detection rate at 5 percent is reported. *Negative:* the unplanted data under random section shuffles (200 replicates of a fully shuffled assignment as the "observed"), rejection rate at p < 0.01 must be at most 2 percent; and a Latin pseudo-label control is not constructible without images, stated.

## Result rules

A pairwise sequence result counts only if it survives the Bonferroni bar and the planted control showed the test could see it. Everything else is reported as null with the p. Limits to write: ZL transcription of tiny marginal glyphs is uncertain (Zandbergen and the project owner both note that marginal glyphs are hard to read; F49 numerals are not transcribed); sequences are short (6 to 34), so LCS power is limited and the positive control quantifies this; which text line each marker is beside is inferred from ZL order, not from the page image; F66 row pairing unavailable; F1r not testable.
