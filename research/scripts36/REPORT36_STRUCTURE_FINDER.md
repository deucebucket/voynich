> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 36 report: bottom-up structure finder (bath section first, then each section)

The report file write was refused in the agent session, so the full report is here in the PR description. Preregistration: `scripts36/PREREG36_STRUCTURE_FINDER.md` (PR #206), amendments A1 (PR #207) and A2 (the project owner's additions, PR #208). Each was merged before the part it covers was measured. Corpus 10b. Refs #173 #188.

## Verdict

**The register-like layout is not supported in any section, the biological (bath) section included.**

- **T4, rows that repeat with one or two fields changed: no section passes.** The test is informative: the simulated register and the litanies pass it, and Timm, Bede and Italian fail it. Biological: 0 of 12,628 same-page line pairs agree on 3 or more of the 5 slot words (P1, P2, P3, L2, L1). The slot-marginal null expects 0.3, and the simulated register on the same skeleton gives 1,139. Every other section also has 0 such pairs.
- **T2, entry templates: uninformative in every section,** for both the primary and the A1 signature. In each section either a negative control beats the slot-marginal null (Timm in biological, stars and text_only; Bede and Italian on the whole text) or the simulated register fails it. Voynich fails the T2 statistic in every deciding cell. Listing with 20,000 permutations finds 3 small templates in the whole book, 6 or 7 lines each, and none in biological or stars.
- **T1, slot constraint: passes everywhere (herbal in both A and B), but the pattern is the line-edge effect, not fields.** The interior slots (P2, P3, MID, L2) are more uniform than the line average. P1 and L1 are more varied: P1 has p-, pch-, tch- and dch-initial words, and L1 has -m endings (8.5×) and words like oly, oldy and ldy. Bede split into natural sentences passes T1 too.
- **T3, labels recurring on their own page: no section passes.** Biological: 24.4% of 127 label tokens occur in their own page's text, against a shuffled-label null of 23.8% (p 0.48). The simulated register gives 100% against 59% (p 0.001), and its random-label negative gives 53.9% against 53.4% (p 0.34).

The project owner's later questions (A2):
- **A, interchanging symbols.** The one-glyph swap partners are mostly *positional*: the two sides sit in different line positions or after different preceding glyphs. This holds whole-book for qo/o, ch/sh, k/t, a/o, y/o, d/s, l/r and n/r. i/ii is free, and p/f, cth/ckh and e/ee are undetermined. Rare glyphs (the @-codes etc.) behave like variants of ordinary words: 76% of rare-glyph word types have a one-glyph variant elsewhere in the book, against 57% for matched ordinary words (z 10).
- **B, names.** Label words form stem families (a shared stem with 3 or more endings) far more than length-matched running-text words: zodiac 16 types against 0.5 expected, pharmaceutical 9 against 0.4, cosmological 9 against 1.8. Zodiac and biological labels are found exactly in running text more often than label-shaped random strings. On each zodiac month page, the labels are near-copies of each other more often than chance (131 identical-or-one-edit pairs within pages against 70 expected). The Latin-script month names and the f116v Latin line are not in the EVA transcription, so they could not be matched.
- **C, a different place in the book.** By the cadence features, **biological is the most repetitive / list-like unit** and **stars (hand 3) the most varied / prose-like.** On the Latin genre axes, biological scores list +2.25 and verse +1.35, stars list −1.87, hand 2 +1.32, hand 3 −1.99. This is a resemblance within the book. The C1 "differs from the rest" test could not be gated, because the litany positive control has only one 2,000-word block.

No meaning is given to any word.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Controls (T1-T4)

| Control | Role | T1 | T2 primary | T2 A1 | T4 | T3 |
|---|---|---|---|---|---|---|
| Simulated register (name, day, month, amount, notes, item, last; habitual amount/item per name; day runs of 2-6 lines) on the voynich_running skeleton | positive | pass, all sections | pass | pass in bio and stars; fails herbal B, pharma, text_only | pass, all sections (bio S3 1,139 vs 448, z +29) | pass in every section (all: 100% vs 59%) |
| Litanies (data20 `litany_all`, natural lines) | positive, real list text | pass (P1 z −14, L1 −17) | pass (z −25) | pass | pass (S3 124 vs 3.3) | no labels |
| Timm fake (seed 36) | negative | fail, all sections | passes in bio, stars and text_only | passes in bio and stars | fail | n/a |
| Bede, pseudo skeleton (bio-size slice / whole) | negative | fail / fail | fail / passes (p 0.008) | fail / fail | fail / fail | n/a |
| Italian prose, pseudo skeleton (slice / whole) | negative | fail / fail | fail / passes (z −6.1) | fail / fail | fail / fail | n/a |
| Simulated register, random-name labels | negative T3 | | | | | fail (p 0.34) |
| Bede, natural sentences | comparator | pass | pass | fail | pass | n/a |

T1 and T4 are informative everywhere. T2 is uninformative everywhere. Timm passes the slot-marginal null because its local self-copying makes the words within a line alike.

## Per-section slot table (T1: class = (first unit, last unit); z vs within-line shuffle, 5,000 permutations; * = Holm p < 0.01 over 11 slots)

A negative z means the slot is more constrained than the line average.

| Section (lines) | P1 | P2 | P3 | MID | L2 | L1 | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **biological** (725) | +4 | −5* | −6* | −7* | −4* | +2 | +5 | −6* | −4* | −5* | +2 |
| herbal (1,568) | +3 | −8* | −6* | −9* | −3* | −2 | +4 | −8* | −5* | −5* | −1 |
| herbal A (1,188) | +1 | −8* | −5* | −6* | −2 | −3 | +3 | −7* | −4* | −4* | −2 |
| herbal B (374) | +2 | −4* | −3* | −7* | −3* | 0 | +2 | −4* | −4* | −4* | +1 |
| stars (1,160) | +5 | −8* | −8* | −20* | −3* | +1 | +9 | −10* | −11* | −8* | +3 |
| pharmaceutical (222) | +2 | −2 | −3* | −5* | −3* | +1 | +3 | −4* | −3* | −1 | +1 |
| text_only (223) | +2 | −4* | −3 | −5* | 0 | 0 | +1 | −3 | −2 | −3 | +2 |

- **Paragraph-first and paragraph-last lines removed:** biological keeps P2, P3, MID, L2, R2 and R4.
- **Word level:** biological keeps P2, MID, R2 and R3; herbal gains L1 (repeated line-final words); stars gains P1.
- **What sits in the biological slots:** P1 has p- (8.2×), dch- (5.5×), pch- (5.0×) and tch- (4.6×) initial words (pol, dshedy, dchedy, tchedy). P2/P3 have sh- and qo- words (sheedy, shey, qokeedy). L1 has -m (8.5×) and a/l/r-initial words (oly 7.3×, oldy, ldy, lol). MID is within 1.2× of the line average.

## Recurring templates (slot-marginal, 20,000 permutations, Holm; D2)

| Cell | Signature | Template | Lines (null) | EVA examples |
|---|---|---|---|---|
| herbal A | prefix, P1 P2 L2 L1 | o / ch / k / ch | 6 (0.5) | `f4v:14: ochody chy key chtody`; `f8r:20: or cho kesey shey o kal chal` |
| pharmaceutical | prefix, P1 P3 L1 | y / ch / other | 6 (1.0) | `f88r:28: ykar cheol chol chey ckhey s or shear ar alsy`; `f100r:26: yaiin chekeey chol cholody chos olchor qokeol okeeol cheols al` |
| text_only | suffix, P1 P2 L2 L1 | r / y / n / y | 7 (1.6) | `f1r:3: syaiir sheky or ykaiin shod cthoary cthes daraiin sy`; `f1r:7: odar c'y shol cphoy oydar sh s cfhoaiin shodary` |

Biological and stars have none (33 and 48 candidate signatures). For comparison, the simulated register has 2 to 13 templates in biological, covering 9-16% of lines, and the litany has 6 covering 31% (e.g. `te rogamus audi nos`, 26 lines against 2.7 expected).

## Names that recur (T3: own-page hit rate vs shuffled labels, 1,000 permutations)

| Section | Labels | Hit | Null | p |
|---|---|---|---|---|
| **biological** | 127 | 0.244 | 0.238 | 0.48 |
| pharmaceutical | 250 | 0.076 | 0.071 | 0.38 |
| zodiac | 350 | 0.117 | 0.099 | 0.079 |
| cosmological | 220 | 0.214 | 0.198 | 0.18 |
| astronomical | 150 | 0.080 | 0.068 | 0.28 |
| text_only | 65 | 0.231 | 0.190 | 0.051 |
| herbal | 37 | 0.108 | 0.118 | 0.75 |

The biological labels that do occur in their page's text are short, common words (dal, l, o, s, y, otedy, qokal, shedy). Their paragraph occurrences sit in the same slots as elsewhere (89 occurrences, 48% MID, p 0.96).

## Register-like repeats (T4)

| Cell | Lines | S3 | Slot-marginal null (p) | Pairs differing in k = 0 / 1 / 2 / 3 slots |
|---|---|---|---|---|
| **biological** | 695 | 0 | 0.3 (1.00) | 0 / 0 / 0 / 27 |
| herbal A / B | 961 / 346 | 0 / 0 | 0.0 / 0.0 | 0/0/0/6 and 0/0/0/4 |
| stars | 1,120 | 0 | 0.1 | 0 / 0 / 0 / 18 |
| pharmaceutical / text_only | 214 / 218 | 0 / 0 | 0.0 | 0/0/0/1 and 0/0/0/7 |
| sim biological | 695 | 1,139 | 448 (0.001) | 14 / 139 / 443 / 2,512 |
| litany | | 124 | 3.3 (0.001) | 9 / 1 / 30 / 65 |

The closest biological pairs share only 2 slot words, for example:
- `f77r:16: sshedy qotaiin chedy qokaiin shedy qolcheedy qokeedy lol` and `f77r:17: qoteedy qoteedy qokedy sheed qeey saiin sheety qokeedy lol`

## A. Substitution families (amendment A2)

Planted Bede control:
- Free variant (o→l in 50% of occurrences): twin (page ratio 1.71, Holm p 0.0004) and free (slot p 0.52). As planted.
- Positional variant (line-initial i→e): positional (slot TV 0.97, p 0.0004) but **not twin** (page ratio 1.08, p 0.14).

So **A3 (free vs positional) is informative, and A2 (twins) is not** under the gate. The twin numbers below are exploratory.

| Swap (whole book) | Partner pairs / eligible types | Page twins ratio | Same-line twins (obs / null) | Class |
|---|---|---|---|---|
| qo/o | 389 / 727 | 0.96 | 258 / 151 | positional (slot and preceding unit) |
| ch/sh | 476 / 1,891 | 1.00 | 199 / 158 | positional (slot) |
| k/t | 460 / 2,032 | 0.98 | 169 / 102 | positional (slot) |
| p/f | 41 / 401 | 1.48 | 0 / 0 | undetermined |
| cth/ckh | 96 / 228 | 1.12 | 13 / 8 | undetermined |
| e/ee | 525 / 3,185 | 1.03 | 204 / 127 | undetermined |
| i/ii | 228 / 1,393 | 0.87 | 126 / 111 | **free** |
| a/o | 658 / 2,942 | 0.96 | 138 / 101 | positional (slot) |
| y/o | 512 / 3,289 | 0.99 | 81 / 56 | positional (slot) |
| d/s | 264 / 2,585 | 0.92 | 36 / 43 | positional (slot and preceding unit) |
| l/r | 561 / 2,420 | 0.98 | 282 / 167 | positional |
| n/r (final) | 132 / 893 | 0.85 | 24 / 22 | positional (slot) |

- **Biological only:** positional for qo/o, ch/sh, y/o and d/s; free for cth/ckh, i/ii, a/o and n/r. "Free" here also means little power (17-119 pairs).
- **Twins:** swap partners do not share pages beyond a within-section page shuffle (ratios 0.85-1.15). They share *lines* more often: 1.3-1.7× for qo/o, k/t, e/ee, a/o and l/r. The Timm fake shows twins at every level (page ratios 1.2-4.3), so Voynich is not Timm-like at page level.
- **Rare glyphs:** 524 word types with a rare unit (mostly @-codes). 76.3% have a one-unit variant in the book, against 57.2% for frequency- and length-matched ordinary words (z 10.3, p 0.001). On the same page the rate is 49.3% against 45.5% (p 0.005, 200 shuffles; Timm also passes this). Bede does not (2% vs 7%).

## B. Names (amendment A2)

- **B1, label types in running text.** Exact matches: zodiac 50% vs 40% for label-shaped random strings (p 0.001); biological 70% vs 49% (p 0.001); pharmaceutical 45% vs 43% (p 0.30); cosmological 56% vs 50% (p 0.013); astronomical 54% vs 51%; herbal 57% vs 77%. Controls: the simulated register names give 100% vs 38% (pass), and its random strings 0% vs 21% (fail), so the exact measure is informative. The one-edit measure is **not** informative: the random-string negative passes it (75% vs 63%). The null of label-shaped random strings is lenient, so B1 shows that labels are made of the book's ordinary words more than random strings are. It does not show that they are names.
- **B2, stem families (stem + ≥ 3 endings).** Zodiac 16 types in families vs 0.5 (p 0.001), e.g. okeo-d/l/r/s, okala-l/m/r, ota-l/m/r, okeeo-l/m/s. Pharmaceutical 9 vs 0.4 (oko-l/r/s, cho-l/r/s, da-m/n/r). Cosmological 9 vs 1.8 (p 0.007). Biological 3 vs 0.0 (oka-l/n/r; p 0.017, does not pass). All labels: 90 vs 16. Controls: planted families 21 vs 0.06 (pass); the simulated register names alone 0 vs 0.08 (fail); the Latin litany against Bede 29 vs 12.7 (inflection makes families). Limit: a small label set made of a few common onsets (zodiac labels mostly start ot/ok/o) makes families more easily than a random draw from the whole book.
- **B3, zodiac month pages:** labels on the same month page are identical or one edit apart 131 times against 70 expected (z +7.4), and across month pages 693 against 754. Each month page has its own family of near-identical labels. This is not a set of names repeating across months.
- **B4, appendix and marginal sequences (descriptive):**
  - f116v has only 2 EVA label tokens (`oror`, running-text frequency 5; `sheey`, 144). Its Latin-script line and the 12 month names (data24) are not in EVA and were not matched.
  - The f49v, f66r and f76r columns are single glyphs (f, o, r, y, s, d and @-codes).
  - f75v's labels are all common running-text words (dal 214, qokal 191, otedy 140).

## C. Section contrast and genre cadence (amendment A2)

Mean features per 2,000-token block:

| Unit | TTR | book-rare | top-10 | word length | repeat within 5 | words/line CV |
|---|---|---|---|---|---|---|
| biological | 0.327 | 0.121 | 0.238 | 4.25 | 0.063 | 0.28 |
| herbal | 0.454 | 0.200 | 0.174 | 3.91 | 0.044 | 0.37 |
| stars | 0.460 | 0.200 | 0.152 | 4.56 | 0.033 | 0.26 |
| pharmaceutical (1 block) | 0.436 | 0.212 | 0.187 | 4.33 | 0.046 | 0.45 |
| text_only (1 block) | 0.442 | 0.168 | 0.163 | 4.22 | 0.043 | 0.26 |

- **C1, unit vs rest (pages permuted within Currier):** biological differs (distance 22.5 vs 4.4, Holm p 0.003); herbal and stars do not (p 0.028). Currier A vs B differ (p 0.002). Hand 2 (bath) and hand 3 (stars) differ; hand 1 does not (p 0.94).
  - The C1 gate was **not met.** The held-out litany has only 1,773 tokens, so it cannot form the 2 blocks the test needs and the positive control could not be run. Bede split into arbitrary units flags nothing (negative behaves).
  - So C1 is reported descriptively.
- **C2, genre axes** (Latin: litany = list, hymns + psalms = verse, Bede + Caesar = prose; units standardised within their own text).
  - Controls: the held-out litany (1 short block) projects list +7.6 and verse +2.1; Bede units project list −0.3 to −0.7.
  - Voynich, list axis: **biological +2.25** (verse +1.35), hand 2 +1.32, hand 1 +0.67, pharmaceutical +0.63, herbal +0.55, Currier A +0.65, Currier B −0.30, text_only −0.78, **stars −1.87**, hand 3 −1.99.
  - The list axis is driven by repetition (rep5, top-10 share) and low TTR. Biological is the most repetitive part of the book and stars/hand 3 the most varied.
  - Nothing here looks like dialogue. No dialogue text exists locally; Italian prose (Decameron) stands in, and its Italian verse axis gives biological −1.33.

## Deviations

- **D1.** T1 was rerun with 5,000 permutations, because the Holm floor with 1,000 permutations over 11 slots (0.011) made a pass impossible, even for the positive controls.
- **D2.** The template listing uses 20,000 permutations for the same floor reason. The T2 gate is unchanged.
- **D3.** Part A uses 5,000 permutations (12 swaps). Part C blocks under 2,000 tokens are reported but not tested.
- **D4.** In the rare-glyph same-page null, the query tokens stay in place while the other tokens are shuffled. This changes the page multisets slightly.
- **D5.** The C positive control could not reach 2 litany blocks.
- **D6.** The T3 sim labels skip zodiac pages, which have no running text.

## Limits

- T4 misses registers whose rows are all unique, entries that span several lines or do not start at a line start, and a script that spells the same field differently each time. The class-level guard, T2, was uninformative.
- T1 cannot separate lists from prose.
- The litany is the only real list text available locally, and there is no local dialogue text.
- The biological section is all Currier B.
- The Latin-script month names and the f116v Latin line are not in EVA.
- Each genre position is a resemblance on these features and says nothing about content.

## Files

- Scripts: `scripts36/common36.py`, `361_slots_templates_repeats.py` (T1/T2/T4), `362_labels.py` (T3), `363_verdict.py`, `364_templates.py`, `365_slot_profile.py`, `366_figure.py`, `367_substitution.py` (A), `368_names.py` (B), `369_cadence.py` (C), `370_figure_abc.py`.
- Results and figures: `results36/*.json`, `results36/round36.png`, `results36/round36_abc.png`.
- CPU only, about 15 minutes in total.

Refs #173 #188

🤖 Generated with [Claude Code](https://claude.com/claude-code)

[removed]

