# Ledger of prior Voynich research

Built 2026-11-18. One file per claim in `claims/`, downloaded papers, code and data in `sources/`, three retests in `retests/`.

Each claim file gives the citation, the exact claim, method, data, controls, a verdict on each of the ten audit holes, what later work did to it, whether it can be retested with this repo, and a priority.

**Hole numbers used below**

1. No positive control. 2. No own-shuffle baseline. 3. Single run, no variance. 4. Contaminated or mismatched controls. 5. Train/test leakage. 6. Saturating or ill-posed metric. 7. Narrow test, broad conclusion. 8. Transcription dependence. 9. Overclaiming. 10. Multiple comparisons.

The "holes" column lists the holes judged present ("yes"). Holes judged "unclear" are in the claim file.

## All claims

| Claim | Year | Status | Holes | Retest priority |
|---|---|---|---|---|
| [Friedman: synthetic language](claims/friedman-synthetic-language.md) | 1944-70 | untestable | 1 2 3 7 8 9 | low |
| [Currier: languages A/B, two hands](claims/currier-languages-hands.md) | 1976 | supported (as two populations); "languages" contested | 1 2 3 5 7 8 10 | medium |
| [Davis: five scribes](claims/davis-five-scribes.md) | 2020 | supported by one expert method; text-based confirmation is confounded | 1 3 | medium |
| [Stolfi: crust-mantle-core word grammar](claims/stolfi-word-grammar.md) | 2000 | supported (ordering constraint) | 1 2 3 5 6 8 10 | medium |
| [Stolfi: Chinese / tonal language](claims/stolfi-chinese-tonal.md) | 1997-2002 | contested | 1 2 3 4 6 7 8 10 | low-medium |
| [Rugg: table-and-grille hoax](claims/rugg-table-grille-hoax.md) | 2004, 2016 | contested | 1 2 3 4 5 6 7 8 9 | medium |
| [Schinner: random-walk analysis](claims/schinner-random-walk.md) | 2007 | measurements supported; "hoax" contested | 1 2 3 4 7 8 9 | medium |
| [Timm & Schinner: self-citation generator](claims/timm-schinner-self-citation.md) | 2014, 2020 | contested; **retested: part supported, part refuted** | 2 3 4 5 6 7 8 9 10 | high (done in part) |
| [Montemurro & Zanette: keyword-section information](claims/montemurro-zanette-keywords.md) | 2013 | measurement supported; **inference refuted by retest** | 1 4 7 8 9 | high (done) |
| [Reddy & Knight](claims/reddy-knight-2011.md) | 2011 | supported as measurements; abjad contested | 1 2 3 4 7 8 | low (abjad: medium) |
| [Amancio et al.: network statistics](claims/amancio-network-statistics.md) | 2013 | measurement supported; inference has the M&Z gap | 1 4 7 8 9 10 | medium |
| [Bax: plant-name readings](claims/bax-plant-names.md) | 2014 | contested; untestable as published | 1 2 3 5 6 7 8 10 | low |
| [Cheshire: proto-Romance](claims/cheshire-proto-romance.md) | 2019 | refuted | 1 2 3 5 6 7 8 9 10 | low |
| [Hauer & Kondrak: Hebrew anagrams](claims/hauer-kondrak-hebrew-anagram.md) | 2016 | contested | 2 4 6 8 10 | medium |
| [Naibbe cipher (Greshko)](claims/naibbe-cipher.md) | 2025 | supported as existence proof; **refuted by retest for word order and page structure** | 5 8 10 | high (done) |
| [Verbose-cipher proposals](claims/verbose-cipher-proposals.md) | 1976-2022 | contested | 2 4 6 10 | high |
| [Zandbergen: transliterations and statistics](claims/zandbergen-transliteration-statistics.md) | 1998-2022 | supported | 2 3 | high (as a standing check) |
| [Bowern & Lindemann: character entropy, review](claims/bowern-lindemann-character-entropy.md) | 2020-21 | entropy gap supported; "language-like above the word" contested | 1 2 4 7 | low (entropy), medium (review) |
| [Line-position effects](claims/line-position-effects.md) | 1976-2022 | supported | 1 2 3 8 10 | **high (not yet done)** |
| [Radiocarbon dating](claims/radiocarbon-dating.md) | 2009 | supported for the vellum; not peer reviewed | 7 | none |
| [Multispectral imaging, ink analysis](claims/multispectral-imaging.md) | 2009-2024 | supported for ten pages | 3 7 | none |
| [Gaskell & Bowern: gibberish](claims/gaskell-bowern-gibberish.md) | 2022 | supported in general; **one claim weakened by retest** | 2 4 10 | high (done for one metric) |
| [Zattera: 12-slot word structure](claims/zattera-slot-grammar.md) | 2022 | supported | 1 2 3 5 7 10 | medium |
| [Sterneck et al.: topic modeling](claims/sterneck-topic-modeling.md) | 2021 | supported as clustering | 1 2 7 8 10 | medium |
| [Matlach et al.: symbol periodicity](claims/matlach-symbol-roles.md) | 2022 | contested | 2 4 7 8 10 | low-medium |
| [Landini: spectral analysis](claims/landini-spectral-analysis.md) | 2001 | measurement supported; superseded | 1 3 4 6 7 8 9 | low |

Added beyond the brief because they are credible and bear on the project: Gaskell & Bowern, Zattera, Sterneck et al., Matlach et al., Landini, and (inside other files) Bowern & Gaskell 2022, Hermes 2022, Farrugia et al. 2022, Boxer 2022, Smith & Ponzi 2019, Lindemann 2022, Rugg & Taylor 2016.

## Shared holes

How often each hole is present across the 26 claims:

| Hole | Claims with it |
|---|---|
| 2. No own-shuffle baseline | 19 |
| 7. Narrow test, broad conclusion | 18 |
| 8. Transcription dependence | 18 |
| 1. No positive control | 17 |
| 3. Single run, no variance | 16 |
| 10. Multiple comparisons | 15 |
| 4. Mismatched controls | 13 |
| 6. Saturating or ill-posed metric | 9 |
| 9. Overclaiming | 8 |
| 5. Train/test leakage | 8 |

What recurs, and what the project can do with it:

**1. The two-box inference.** Almost every statistical paper tests "language" against "random shuffle" or "language" against "these few other texts", then reports the result as if only two possibilities existed. Montemurro & Zanette, Amancio et al., Landini and the Bowern-Lindemann review conclude "language-like". Schinner, Rugg and Timm conclude "hoax" from the same kind of evidence. The missing control is always the third box: structured text with no meaning (a generator, human gibberish) and meaningful text under a cipher. All three now exist as public data in `sources/`. *Exploit:* every round should run the Timm & Schinner text, the Naibbe ciphertext and the gibberish samples next to the language controls. The M&Z retest shows what this buys: the field's most cited "it is language" statistic is passed by a meaningless generator and failed by an enciphered Latin text.

**2. Other texts instead of own shuffle.** Nineteen of 26. A statistic is compared with Latin or English, not with the same text shuffled at line, page and whole-book level. This hides which level a signal lives at. The round-10 foundation already found one case (word MI beyond distance 5 is page vocabulary, not word order). The retests found two more: four fifths of "similar words are near each other" survives a page-preserving shuffle, and round 4's word-length correlation at lags 2 and 3 is entirely line and page composition. *Exploit:* `lib10.null_dist` with the three shuffle levels, plus the same-line-position shuffle in `retests/common/`, answers "which level" for any statistic in one call.

**3. Generators and ciphers built from the manuscript, then scored on what they were built from.** Rugg's table, Timm & Schinner's rules and seed line (70% of the generator's tokens are existing Voynich words, by its own header), the Naibbe tables, Stolfi's and Zattera's grammars. Matching word shape, glyph frequency, Zipf and word length is then by construction. *Exploit:* score every model only on statistics its design did not use. Word-length autocorrelation, adjacent one-edit excess and section information are three such statistics, and no published model passes all three.

**4. Line and page structure left out.** The best-attested facts about the text are positional (Currier, Feaster, Stafford), and most tests treat the text as one stream. Gaskell & Bowern and Bowern & Gaskell use 200-word windows, which cannot see pages at all. *Exploit:* the `data10/` controls on the Voynich skeleton make line-level negative controls free, and Dante's verse lines give a positive control.

**5. One transliteration, spaces trusted.** Eighteen of 26. The exceptions are the Yale group (three to five transliterations) and Zandbergen. *Exploit:* three independent transliterations are now on disk, and two already load into the `lib10` token format.

**6. Controls from the wrong shelf.** Modern Wikipedia, newswire, the Universal Declaration of Human Rights, Bible translations, 200-word student samples. Nobody has used a fifteenth-century herbal or recipe collection in Latin, Italian or German as the control. The Gaskell-Bowern bundle in `sources/` has the nearest things (Pliny, a German herbarium, the *Cruydeboeck*, *Secreta Alberti*, *Della Pittura*).

**7. Search without correction.** Name-matching work (Bax, Cheshire, the Hauer-Kondrak follow-up sentence) searches several languages with loose matching and reports hits. The statistical papers scan parameters (M&Z's partition size, 42 metrics, 22 ciphers, a sweep log of cipher variants) and report the best. *Avoid:* write the prediction and the pass mark before running, as rounds 3 to 9 did, and keep doing it.

**8. Physical results quoted beyond their reach.** The radiocarbon result dates the vellum and has never been published in a journal. The multispectral imaging covers ten pages.

## Which prior work had the same holes as the previous agent

The errors documented for rounds 1 to 9 in `REPORT10_FOUNDATION.md`, plus what the README itself shows: nulls run on one seed; a headline metric sitting on its ceiling; contaminated controls (English text used as Latin, a damaged Dante, Bede with boilerplate and sentence-length "lines"); labels counted as running text; "not a cipher" concluded from tests of Latin and Italian only; one transliteration with spaces trusted; a home-made generator standing in for the published one; and a net position worded past the evidence.

| Previous agent's hole | Published work with the same hole |
|---|---|
| Single-seed nulls, no spread (3) | Timm & Schinner (one generated text, seed 19); Schinner; Rugg; Reddy & Knight; Stolfi; Currier; Landini |
| Saturating headline metric (6): neighbor diversity at its ceiling | Stolfi's grammar (96.5% recall from a grammar that accepts 10^20 strings); Zipf's law as evidence in Rugg and in Timm & Schinner; anagram-plus-dictionary hit rates in Hauer & Kondrak; "looks binomial" in Stolfi's length argument |
| Mismatched controls (4): verse against prose, sentence "lines", different sizes | Reddy & Knight (newswire, Quran, pinyin); Hauer & Kondrak (UDHR); Amancio (one book in 15 translations); Gaskell & Bowern (200-word student samples); Matlach (Bibles); Stolfi (byte-length Vietnamese) |
| Narrow test, broad conclusion (7): Latin and Italian only, then "not a cipher" | Lindemann & Bowern ("not attributable to ... substitution cipher" from one-to-one substitution only, corrected by Bowern & Gaskell 2022); M&Z, Amancio, Landini ("not random" reported as "linguistic"); Schinner, Rugg ("not like language" reported as "hoax"); Zattera ("no natural language has slots", untested) |
| No own-shuffle baseline (2) in some rounds | 19 of 26, see above |
| One transliteration, spaces trusted (8) | 18 of 26 |
| Home-made stand-in for a published model: the round-1 "Timm-style" generator | No direct analogue. But note the consequence: rounds 3, 4 and 7 argued against "the copy-and-mutate mechanism" using that stand-in. The published generator text behaves differently (see below) |
| Overclaiming (9): README "net position" | Cheshire; Rugg; Schinner's title; M&Z's "genuine linguistic structure"; Timm & Schinner |

Published work that did **better** than the previous agent on a given hole, and is worth copying: Amancio et al. (every measure normalized by many shuffles of the same text); Montemurro & Zanette (analytic shuffle expectation); Hauer & Kondrak (enciphered known texts as positive controls); the Yale group (several transliterations, sample-size variance); Greshko (20 replicate ciphertexts, public code and data, a stated list of failures).

## Overlaps with the previous agent's rounds

| Round | What it did | Published work that already did it or answered it | Verdict |
|---|---|---|---|
| 1 | Conditional entropy 2.62 against 3.48; substitution solver against Latin and Italian; word length | Bennett 1976 (first h2 result); Zandbergen's entropy pages; Lindemann & Bowern 2020 (311 languages, three transliterations); Stolfi 2000 and Reddy & Knight 2011 (word length); simple substitution has been excluded since Friedman and Tiltman | **Duplicate.** The solver numbers also have to be redone because of the English "Latin" model (foundation report) |
| 2 | Behavioral word classes; function-word candidates; A and B share classes | Reddy & Knight 2011 (previous word improves prediction by 8.85% against 151% for English: the published form of "words almost never repeat a neighbor"); M&Z 2013 and Amancio 2013 (keyword lists); Reddy & Knight's HMM and Currier (A/B) | **Mostly answered.** The clustering itself is new but untested against nulls |
| 3 | Column reading, reversals; one-edit closeness | Timm 2014 (one-edit network of the vocabulary); Reddy & Knight (no long-distance word correlation). No published reading-order test that I found | Reading-order part is **new**; the one-edit part is **duplicate** |
| 4 | Line frames; cadence against Latin; word-length rhythm +0.141 / +0.080 / +0.069 | Gaskell & Bowern 2022 report the positive word-length autocorrelation (+0.08 to +0.19 across five transliterations) and credit Matlach et al. 2022 as the only earlier mention | **Duplicate for the rhythm, and the retest corrects it:** lag 1 is real (z = +13 against the within-line shuffle); lags 2 and 3 are line and page composition (z = +0.6 and -2.1). The frame test is new |
| 5 | Boustrophedon | Nothing published that I found. Currier's line-as-unit and Feaster's left-to-right gradients already imply a consistent direction | **New, low value** |
| 6 | Pig-Latin-type ludlings of Latin and Italian | Bowern & Gaskell 2022 ran 22 manipulations (affix rewriting, vowel removal, letter sorting, nulls, bigraphs, the Crema cipher) and found that some **do** move Latin toward Voynich on character-level metrics | **Answered more broadly, with a different conclusion.** Round 6's "general kill" also rests on the saturated metric |
| 7 | Affix system; strip test | Tiltman 1967 (beginners, middles, enders); Stolfi 2000; Reddy & Knight 2011 (ran the Linguistica morphology learner, got prefix+stem+suffix signatures); Zattera 2022 | **Duplicate**, except the strip-and-compare-with-Latin control, which the literature lacks |
| 8 | Combination grid; three re-carvings of the alphabet; flags the spaces | Lindemann & Bowern 2020 (maximal against minimal transliteration, same conclusion: re-carving does not close the gap); Zattera 2022 (slot alphabet); Zandbergen (uncertain spaces are marked in ZL) | **Duplicate for re-carving and spaces.** The grid is a coarse form of Zattera's slots |
| 9 | Two interleaved streams | Reddy & Knight 2011 mention interleaved texts as a case that would create long-distance correlations and find none. No published split test | **Mostly new.** Its opening sentence on multispectral imaging overstates: ten pages were imaged, not the book |

Open items the README lists, and what the literature offers:

- **"Codebook systems remain formally untested."** Stolfi (2000) proposed a specific codebook with number-like codes that yields the binomial word lengths. Hermes (2022) worked through Trithemius's *Polygraphia* III as a code that looks like an artificial language. Neither has been run against nulls. This is a real gap in the field, not just in the project.
- **"The word carving has not been tested."** The ZL uncertain-space marks are the published handle on it; the foundation's `merge_uncertain_spaces` uses them. Zattera reports that many "abnormal" words look like two words joined.
- **"The generated-text family remains the least-dead direction, but the specific copy-and-mutate mechanism is cut against by rounds 3, 4 and 7."** Those rounds used a home-made generator. On the published generator text: the adjacent near-copy excess matches the manuscript in sign and rough size; the word-length autocorrelation is absent; the section information is nearly three times too large. So the published mechanism is cut against too, but by different evidence from what the README cites.

## What the three retests add up to

Three statistics that no model's design used, each with a positive control and 30-seed own-shuffle nulls:

| Statistic | Voynich | Latin, Italian | Timm & Schinner text | Naibbe ciphertext | Human gibberish |
|---|---|---|---|---|---|
| Word-length autocorrelation, lag 1 | positive, z = +19 | zero, strongly negative | absent | slightly negative | unsigned, wide spread |
| Adjacent words one glyph apart | above shuffle, z = +10 | below shuffle | above shuffle, z = +10 | below shuffle | not tested (samples too short) |
| Section information | 0.17 bits/word | 0.06 to 0.18 | 0.46 | 0.00 | not tested (samples too short) |

No published model reproduces the row for Voynich. Languages fail the first two. The self-citation generator fails the first and overshoots the third. The Naibbe cipher fails all three. These results hold on three transliterations and with uncertain spaces merged. Details and limits: `retests/README.md`.

## Sources

`sources/` holds: open-access PDFs with text extractions (Montemurro & Zanette, Amancio et al., Matlach et al., Reddy & Knight, Hauer & Kondrak, Timm 2014, Lindemann & Bowern 2020, Sterneck et al., Bax 2014, eleven papers from CEUR-WS Vol-3313); Currier's paper as HTML; archived copies of three Stolfi pages and four voynich.nu pages; the ZL and RF transliteration files from voynich.nu; the Timm & Schinner generator repository (code, jar, generated text; images and graph files removed to save space); and Greshko's Naibbe repository, which also bundles the full Gaskell & Bowern dataset.

Not obtained (paywalled or blocked to automated access): the *Cryptologia* articles (Rugg, Schinner, Timm & Schinner, Greshko, Landini, Smith & Ponzi), Cheshire's article, Davis 2020, the Bowern-Lindemann review, the NSA documents, the McCrone report and Davis's 2024 blog post. For these the DOI and bibliographic details were checked against Crossref, and the claim files say which statements come from memory.
