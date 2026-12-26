# Friedman's study groups and the synthetic-language idea

**Year:** 1944-46 (First Study Group), 1962-63 (Second Study Group), statement published 1970
**Status:** untestable as stated; one testable prediction, partly answered by rounds 7-8

## Citation
- W. F. Friedman and E. S. Friedman, "Acrostics, Anagrams, and Chaucer", *Philological Quarterly* 38 (1959), 1-20. The footnote hid an anagram; its solution was printed after his death (C. A. Zimansky, *Philological Quarterly* 49, 1970): "The Voynich MSS was an early attempt to construct an artificial or universal language of the a priori type."
- J. H. Tiltman, "The Voynich Manuscript: The Most Mysterious Manuscript in the World", *NSA Technical Journal* 12(3), 1967 (declassified; nsa.gov).
- M. E. D'Imperio, *The Voynich Manuscript: An Elegant Enigma*, NSA, 1978 (declassified; nsa.gov). No DOI for any of the three.

## Exact claim
The text is not a cipher of an ordinary language. It is a constructed "a priori" language: words built from category roots plus modifying endings, like the philosophical languages of Wilkins and Dalgarno. Tiltman added the working observation behind it: symbols have a fixed order inside words ("beginners, middles, enders") and no simple substitution of any language he tried produced this.

## Method
Hand and punch-card frequency counts, positional tabulations and trial substitutions by wartime cryptanalysts. No written-up statistical test. The conclusion is an expert judgment from the failure of standard attacks.

## Data and transcription
The FSG transcription (First Study Group alphabet), made from photostats and never finished. The second group's RCA-supported transcription was also left incomplete.

## Controls run
None reported. No synthetic-language text was run through the same counts.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | No known a-priori-language text (Wilkins, Dalgarno, Beck) was shown to produce the observed counts |
| 2 | No own-shuffle baseline | yes | Predates the idea; counts only |
| 3 | Single run, no variance | yes | One set of hand counts |
| 4 | Mismatched controls | unclear | No controls at all |
| 5 | Train/test leakage | no | Nothing was fitted |
| 6 | Saturating / ill-posed metric | unclear | Metrics were never defined in print |
| 7 | Narrow operationalization | yes | "Standard ciphers failed" was taken as support for one specific alternative |
| 8 | Transcription dependence | yes | Partial FSG transcription, one glyph carving |
| 9 | Overclaiming | yes | A flat statement of what the manuscript "was", with no published evidence |
| 10 | Multiple comparisons | unclear | Unknown how many hypotheses were tried and dropped |

## Later work
- The known a priori languages date from the 1600s; the vellum is dated 1404-1438 (see `radiocarbon-dating.md`). This is the standard objection.
- Tiltman's ordering observation was confirmed and formalized by Stolfi (`stolfi-word-grammar.md`) and Zattera (`zattera-slot-grammar.md`).
- Stolfi (2000) showed a codebook with Roman-numeral-like word codes gives the observed binomial word-length distribution (`stolfi-chinese-tonal.md`). That is the nearest thing to a quantitative version of Friedman's idea.

## Retestable?
Partly, with repo data. A synthetic-language text predicts that prefixes mark categories and endings mark modifications, so (a) prefix and suffix choice should be close to independent given the root, and (b) words sharing a root should share contexts. Round 8's combination grid measured (a) on one seed: fill 5.84% against a null of 8.04%, "combination is real but selective". A positive control exists and is free: Wilkins' *Essay* (1668) tables and Dalgarno's lexicon are public domain, and a small generator from either gives a known a-priori-language text.

## Retest priority
**Low.** The claim has no published test to redo, and the anachronism is unresolved. The codebook variant belongs with the round the README already flags as open ("codebook systems remain formally untested").

## Source check
Citations and quotation from memory of the standard literature; the NSA documents were not re-downloaded today.
