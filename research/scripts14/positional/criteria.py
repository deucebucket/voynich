"""Pass/fail criteria for round 14, written BEFORE any test in this package was run
(2026-11-18).  The report quotes these strings verbatim.  Numbers are thresholds, not
results.  The only numbers known beforehand are the single-run probes in
docs/ideas/2026-11-18-rare-words-names-titles.md."""

N_SEEDS = 30        # shuffles per null (lib10.null_dist and the custom nulls)
SEED0 = 1400
Z = 4.0             # significance threshold on a 30-seed z
Z_SPLIT = 2.0       # threshold inside small splits (hand, section)
MIN_SPLIT_N = 30    # a split is judged only with at least this many paragraph starts
N_PERM = 1000       # permutations for the label and decoration tests

CRITERIA = {
    "nulls": (
        "NULLS.  Every positional statistic is compared with 30 seeded shuffles of the "
        "same text: within_line and within_page (lib10), within_paragraph (words "
        "permuted inside each paragraph) and same_line_position (words permuted among "
        "tokens of the same page in the same line-position class: line-first, "
        "line-last, interior).  Shuffles move words, never positions, so corpus word "
        "counts are unchanged."
    ),
    "C1_paragraph_start": (
        "C1.  The paragraph-initial once-only excess is SIGNIFICANT if the once-only "
        "share of paragraph-first words has z > 4 against within_page AND "
        "within_paragraph AND same_line_position.  It is SPECIFIC TO THE FIRST WORD "
        "(not a property of the whole first line) if z > 4 against within_line as well."
    ),
    "C2_line_edges": (
        "C2.  A line-edge effect (line-first excluding paragraph starts, or line-last) "
        "is significant for a statistic if z > 4 against within_line AND within_page."
    ),
    "C3_glyphs": (
        "C3.  A position has its own first-glyph (or last-glyph) distribution if the "
        "Jensen-Shannon divergence between the position's distribution and the corpus "
        "distribution has z > 4 against within_line and within_page.  Single glyphs are "
        "reported only at |z| > 4.8 (Bonferroni for about 400 glyph-by-position cells "
        "at a two-sided 30-seed z)."
    ),
    "C4_controls": (
        "C4.  NEGATIVE CONTROL: the four language texts on the Voynich pseudo skeleton "
        "must show |z| < 4 for the once-only share at every position against "
        "within_line and within_page.  A violation means the method or the skeleton "
        "creates the effect.  REVERSAL: 'languages show the reverse' holds if, in "
        "natural segmentation, at least 3 of 4 controls have a paragraph-first "
        "once-only share at or below the within_page null (z <= 0) while Voynich "
        "passes C1."
    ),
    "C5_splits": (
        "C5.  The paragraph-start effect is MANUSCRIPT-WIDE if C1's within_page z is "
        "> 4 in Currier A and in Currier B separately, and > 2 in every hand and every "
        "section that has at least 30 paragraph starts.  Otherwise it is reported as "
        "local to the splits that pass."
    ),
    "P1_titles": (
        "P1 (positive control, titles).  A unique name-like token is put at paragraph "
        "starts of Latin and Italian.  DETECTED if C1 passes on all four language "
        "texts at 100% injection.  Sensitivity is the lowest injection rate (50, 25, "
        "10%) at which all four still pass.  The decoration test N4 must come out "
        "NEGATIVE on this control (titles are not variants of common words)."
    ),
    "P2_rhyme": (
        "P2 (positive control, verse).  Dante in natural verse lines.  DETECTED if (a) "
        "the line-last last-glyph divergence has z > 4 against within_line and "
        "within_page, and (b) the ending echo (line-final words two lines apart share "
        "their last two letters) has z > 4 against same_line_position, which keeps "
        "the set of line-final words and destroys only their order.  The three prose "
        "controls must fail (b)."
    ),
    "P3_decoration": (
        "P3 (positive control, decoration).  A prefix glyph is attached to the first "
        "word of each paragraph.  DETECTED if C1 passes, the paragraph-first "
        "first-glyph divergence passes C3, and the decoration test N4 comes out "
        "POSITIVE, on all four language texts at 100%."
    ),
    "N1_dispersion": (
        "N1.  Rare words are BURSTY if the share of twice-only types whose two tokens "
        "share a page has z > 4 against the within_section shuffle (global shuffle for "
        "the controls, which have no sections).  Reported with the same statistic for "
        "the controls in natural pages, as ratio to null, because any topical text "
        "passes."
    ),
    "N2_echo": (
        "N2.  Paragraph-first words behave like HEADWORDS if the share of them that "
        "recur in the body of their own paragraph has z > 4 against "
        "same_line_position and within_page, or the share recurring on their own page "
        "has z > 4 against the pi_swap_section null (paragraph-first words exchanged "
        "among paragraph starts of the same section).  Positive control: injected "
        "titles that are repeated once in the body with probability 0.5."
    ),
    "N3_labels": (
        "N3.  Labels REFER TO THE TEXT if the share of label tokens whose word type "
        "occurs in the paragraph text of the same page (and of the same or adjacent "
        "pages) has z > 4 against 1000 permutations of the label sets among "
        "label-bearing pages of the same section.  Positive control: synthetic labels "
        "of which a known fraction q is drawn from the page's own rare words; q = 0.3 "
        "and 0.1 must be detected and q = 0 must not."
    ),
    "N4_decoration": (
        "N4.  Paragraph-first once-only words are DECORATED VARIANTS if the share of "
        "them that become a common type (count >= 5) when the first glyph is removed "
        "or replaced exceeds, with z > 4, the same share for once-only words of the "
        "same length drawn from the rest of the text (1000 draws).  The excess is "
        "EXPLAINED BY DECORATION if, after removing the enriched initial glyphs from "
        "paragraph-first words and recounting, the once-only share at paragraph start "
        "has lost more than 80% of its excess over the line-first level; PARTLY "
        "EXPLAINED between 30% and 80%; NOT EXPLAINED below 30%.  Enriched glyphs are "
        "chosen by rule: at least 3% of paragraph-first words and at least 5 times "
        "their share among all word-initial glyphs."
    ),
    "verdict": (
        "VERDICT RULE.  'Title-like' needs C1 (significant and first-word specific) "
        "plus N4 not explained.  'Decoration' needs C1 plus N4 explained.  'Name-like "
        "(recurring referent)' needs N2 or N3.  None of these assigns a meaning; a "
        "pass states only that a position or a word class is statistically unlike the "
        "rest of the text in the way the matching positive control is."
    ),
}
