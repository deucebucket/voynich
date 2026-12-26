> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 94 preregistration: opener slots, opener cycles, paragraph closers, and daiin as a terminator

Written 2026-11-22 and merged before any round-94 Voynich statistic is computed. Refs #99 (paragraph opener / gallows) and #188. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. In particular no opener start such as `po`, `pch`, `to` and no closer such as `daiin` is read as a Latin, Italian or any other word. Only structure is tested: positions, slot inventories, sequences and associations, as numbers against controls.

## The questions (the project owner, verbatim)

> [project hypothesis, see Research Questions in the ledger]

and, added before this file was merged:

> [project hypothesis, see Research Questions in the ledger]

Hypotheses tested (structure only):

- **H-slot:** the opener word is built from position-specific slots (gallows | second unit | rest) whose inventories differ from those of other words with the same gallows, beyond what line-start position, section, hand, Currier language and local vocabulary (bifolium) explain.
- **H-day:** slot choices covary with page facts (section, hand, paragraph length, position on page, the gallows itself) and/or run through a sequence or cycle from one paragraph to the next (the day-cycle idea above).
- **H-close:** paragraphs end with a closing word class beyond what any line end shows, and the closer pairs with the opener (the settled-accounts idea above).
- **H-period (part 3):** `daiin` marks a sentence/clause end, so the word after a mid-line `daiin` looks like a start, the stretches between `daiin`s are sentence-like, and `odaiin` concentrates at paragraph ends.
- The key-to-the-following-text part was tested in round 91 (no key-like link by alphabet, nulls, reading order or doubled word; `scripts91/REPORT91_OPENER_KEY.md`) and is not retested here.

## Known before this file (disclosure)

- Descriptive counts in the round brief (corpus 10b `voynich_running`, not certified, not part of any round): after the opener gallows `o` follows 45.6% (same gallows mid-line 21.3%), `sh` 15.5% (3.8%), `e` 18.6% (33.7%), `a` 7.6% (19.8%); top opener starts `po` 127, `pche` 64, `to` 44, `tsh` 42, `pcho` 38, `psh` 33. Paragraph-final words: `daiin` 30/741 (4.0%; book 2.34%; but line-final `daiin` is also 3.15%), `odaiin` 2/741, `cheody` 7, `olor` 5, `am` 4.
- For part 3 (brief): `daiin` n=816, line-start 19.7%, line-end 15.9%, mid-line 64.3%, paragraph-end 30 (3.7%); `odaiin` n=58, mid-line 81%, paragraph-end 2 (3.4%); base rates line-end 11.8%, paragraph-end 2.1%.
- While writing this file (structure checks only): 741 paragraphs by `par`, 740 start with a `pi` token, all have at least 4 tokens; 2-11+ lines (3 lines most common). Opener first units: p 208, pch 125, t 116, k 78, tch 56, o 31, qo 24, f 20, y 12, fch 12. Every paragraph's last token is line-final (`lf`). `full_texts10` Bede and Italian-prose lines are sentences (split at `[.!?]`), with paragraph flags; Dante lines are verses.
- Round 91: the opener is not a key for the following text; openers are set-apart words (39% of opener types occur in bodies). Round 88: ordinary line starts are a small selected set. Rounds 51/72: line-initial and line-final positions have their own forms. Round 93 (opener gallows details) is preregistered only; its report and catalogue are not merged, so its gallows-detail variables are **not** used here (the gallows identity used below is the transcribed first unit).
- No round-94 code has been run on any corpus before this file.

## Data and positions

- **Voynich:** `lib10.load_corpus("voynich_running", version="10b")`. Paragraph = tokens sharing `par` whose first token has `pi` (740). Lines by `ln`.
- Token positions: **OP** paragraph-initial (first token); **PF** paragraph-final (last token); **LI** line-initial, not OP; **LF** line-final, not PF; **MID** none of these (not line-initial, not line-final).
- **Bifolium** of a page from the ZL3b headers (`$Q`+`$B`, as round 91), page id if missing. **S3** = section x Currier x hand. **S4** = S3 x (first paragraph on its page or not).
- **Gallows units** (Voynich): `p t k f pch tch kch fch cph cth ckh cfh`. **Gallows base** = the p/t/k/f letter of the unit. An opener is a *gallows opener* if its first unit is a gallows unit. For any non-Voynich corpus "gallows units" are that corpus's 4 most frequent opener-initial units (each is its own base).
- **Slots:** slot1 = first unit; slot2 = second unit (`$` if none); rest = the remaining units joined. **Slot-2 class** = the 6 most frequent slot-2 values among gallows openers of that corpus, plus `other`.
- **Book order** = corpus order (folio order of the transcription).
- Statistic for every table test: the G statistic (2 Σ O ln(O/E)) of the contingency table, computed within strata and summed where a test is stratified. Every null has 1999 permutations, seeded by crc32 of (corpus, test, r). We report observed, null mean, null sd, z, ratio obs/mean and p = (1 + #null ≥ obs) / 2000 (one-sided as stated).

## Family 1 (Holm over 19 tests): opener slots, covariates, cycles, closers, pairing

**Part 1a: opener slot inventory.**

- **A1** slot2 of gallows openers vs slot2 of MID words with the same slot1. Null: OP/MID labels permuted within bifolium x slot1.
- **A2 (key control)** the same against LI words with the same slot1 (ordinary line starts). Null within bifolium x slot1.
- **A3** rest of gallows openers vs rest of MID words with the same slot1 and slot2. Null within bifolium x slot1 x slot2.
- **A4** the same against LI words.

**Part 1b: what slot2 follows** (gallows openers, slot-2 class as outcome).

- **B1** x section, **B2** x hand, **B3** x Currier: slot-2 classes permuted over all gallows openers.
- **B4** x paragraph length tertile (tokens), **B5** x page position (first paragraph of page vs later), **B6** x gallows base (p/t/k/f): permuted within S3.
- Descriptive (not tested): the same B1-B3 tables for MID words starting with a gallows unit, so a section effect in openers can be compared with the section effect in ordinary words.

**Part 1c: sequence and cycling** (the day-cycle idea above).

- **C1** lag-1 transitions of slot-2 class between consecutive paragraphs on the same page (both gallows openers). Null: the values of paragraphs 2..n of each page permuted among themselves (the page-first paragraph stays first, so the known first-paragraph gallows effect is kept).
- **C2** the same for gallows base (non-gallows openers coded `none`).
- **C3** periodicity of slot-2 class (non-gallows openers `none`) along book order: A(L) = share of paragraph pairs L apart with the same value; peak(L) = A(L) − (A(L−1)+A(L+1))/2 for L = 2..12; statistic = max over L of peak(L). Null: paragraph order permuted within bifolium.
- **C4** the same for gallows base.

**Part 2: closers.**

- **D1** word type of PF vs LF (the key control: daiin-like words are enriched at every line end). Types with at least 5 tokens among PF ∪ LF, others pooled. Null: the PF label permuted among PF ∪ LF tokens within bifolium.
- **D2** the same, null within bifolium x line-token-count bin (1-3, 4-6, 7-9, 10+), because the last line of a paragraph is often short and need not reach the margin.
- **D3** last unit of PF vs LF, null within bifolium.
- **D4** opener class (gallows base x slot-2 class; non-gallows openers `none`) x closer class (the 10 most frequent PF word types + other). Null: closers permuted among paragraphs within S4.
- **D5** gallows base (or `none`) x last unit of the closer. Null as D4.
- Secondary (not in Holm): per-word PF-vs-LF enrichment (count, ratio, permutation p under the D1 null) for the 15 most frequent PF words and for `daiin`, `odaiin`, `cheody`, `olor`, `am`; D1 within each section and within each hand with its own null.

## Family 2 (Holm over 7 tests): part 3, daiin as sentence/clause terminator

- **Start-likeness scores** (cross-fitted, to avoid scoring a word with its own counts): pages are split into two halves by crc32(page) parity; words on one half are scored with counts from the other. Onset = slot1+slot2 (slot2 `$` if none). LS-score(w) = log P(onset | LI) − log P(onset | MID), PS-score = log P(onset | OP) − log P(onset | MID), add-0.5 smoothing over the onset vocabulary.
- **After-word:** the next token on the same line after a MID instance of the target.
- **Comparators (matched frequency):** the 20 word types whose MID count is closest to the target's MID count (excluding `daiin` and `odaiin`; for controls excluding the target and marker tokens).
- **E1a** mean LS-score after MID `daiin` minus mean LS-score after MID comparator tokens. Null: target/comparator labels permuted among the pooled instances within bifolium. One-sided (greater).
- **E1b** the same with PS-score.
- **E1c** E1a with comparators = all word types ending in `iin` with at least 30 MID tokens (excluding the target), so that an effect of the `-iin` ending on the next word is not mistaken for a terminator.
- **E1d** E1a for `odaiin` (small n; reported with its power from the positive control).
- **E2** inter-`daiin` gaps (tokens strictly between consecutive `daiin`s in the same paragraph, reading order across lines): coefficient of variation. Sentences have more regular lengths than random placement, so lower is sentence-like. Null: tokens shuffled within page (1999 seeds). One-sided (lower). Gap histograms are also reported against sentence lengths of the period controls.
- **E3** count of `odaiin` among PF vs among PF ∪ LF (paragraph end beyond line end), null as D1. One-sided (greater).
- **E3b** the same for `daiin`.

## Controls (run through the full battery before any Voynich number is read)

Every control is laid on the Voynich skeleton with `sim37.lay` (same paragraphs, lines, pages, bifolia, strata); language words come from `full_texts10`.

Negatives:

- `latin` (Bede), `italian` (Dante), `subst_latin` (substitution-encrypted Bede, seed 1), `timm` (`sim37.f3_timm(94001)`), `shuffled_voynich` (tokens within page, seed 94002).
- `shuffled_closers`: Voynich with PF words permuted among paragraphs within S4 (D4/D5 must not fire; D1-D3 keep the class by construction).
- `shuffled_openers`: Voynich with openers permuted among paragraphs within S4 (C1-C4, D4/D5 must not fire).

Positive (each planted on both laid Latin and laid Italian; seeds fixed in code):

- **PC-SLOT** (A1-A4): with prob 0.5 an opener's units after the first are replaced by `o` + one of 5 fixed random rest strings.
- **PC-COV** (B1, B4, B5, B6): each opener draws one of four rules with equal probability and sets slot2 by it: section -> letter, length tertile -> letter, page-first -> letter, slot1 -> letter (fixed random letters).
- **PC-SEQ** (C1, C2): on each page paragraph j gets slot1 = g[(s+j) mod 4] and slot2 = c[(s+j) mod 4] with prob 0.7 (random start s per page).
- **PC-CYC** (C3, C4): paragraph n in book order gets slot1 = g7[n mod 7] and slot2 = c7[n mod 7] with prob 0.6 (period 7).
- **PC-CLOSE** (D1, D2, D3): PF word replaced with prob 0.4 by one of 3 fixed word types (frequency 20-60 in that corpus, sharing a last unit).
- **PC-LINEEND** (specificity for D1-D3): every LF and PF word replaced with prob 0.4 by the same 3 words. D1-D3 must **not** fire.
- **PC-PAIR** (D4, D5): PF word set by the opener's slot1 (4 gallows units -> 4 fixed words with different last units) with prob 0.5.
- **PC-PERIOD** (E1a, E1b, E2, E3): Bede and Italian-prose sentences in order, a pseudo-word `PER` (units `#`,`.`) after every sentence and `PAR` (units `#`,`|`) replacing it at a natural paragraph end. Laid on the skeleton so that every skeleton paragraph and 30% of skeleton lines start at a sentence start (the stream skips ahead to the next sentence start; text reused cyclically if needed); in addition each skeleton paragraph's last token is replaced by `PAR` with prob 0.1. `PER` plays `daiin`, `PAR` plays `odaiin`. The same tests are also run with an ordinary word as target (the word type whose count is closest to `PER`'s); that word should not fire.
- **Natural closer check (reported, not a gate):** the round-63 recipe books (`forme_of_cury`, `good_huswife_1587`, `widowes_treasure_1588`, `gentlewoman_1653`; recipe units, heading units dropped, units of at least 8 tokens) and Bede natural paragraphs, each unit wrapped into lines with token counts cycled from the Voynich line lengths, blocks = units of 40; D1 and D3 only. Formulaic recipe endings, if present, should show as a closer class.

## Gates and labels

A Voynich test **counts** only if:
1. its designated positive controls reach p ≤ 0.05 on both Latin and Italian (for E tests: on both PC-PERIOD texts);
2. it is not Holm-significant on `latin`, `italian`, `subst_latin` or `shuffled_voynich`; for D4/D5 also not on `shuffled_closers` or `shuffled_openers`; for C1-C4 not on `shuffled_openers`; for D1-D3 PC-LINEEND must give p > 0.05;
3. it is Holm-significant in its Voynich family.
If it is Holm-significant on `timm` it still counts but is flagged "Timm also fires (local copying can produce it)".

Labels:
- Part 1a: **OPENER SLOT INVENTORY BEYOND LINE STARTS** if A2 or A4 counts; **OPENER DIFFERS FROM MID-LINE WORDS ONLY** if only A1/A3 count; otherwise **NO SLOT EFFECT**.
- Part 1b: list the covariates that count.
- Part 1c: **SEQUENCE/CYCLE** if any of C1-C4 counts, else **NO SEQUENCE OR CYCLE DETECTED**.
- Part 2: **CLOSER CLASS BEYOND LINE END** if D1 and D2 count; **CLOSER DIFFERENCE EXPLAINED BY SHORT LAST LINES?** if D1 counts and D2 does not; else **NO CLOSER CLASS BEYOND LINE END**. **OPENER-CLOSER PAIRING** if D4 or D5 counts, else none.
- Part 3: **DAIIN BEHAVES LIKE A TERMINATOR** only if (E1a or E1b) and E1c and E2 count; **PARTIAL** if some count; **NO TERMINATOR SIGNATURE** if none. `odaiin` as paragraph-end marker: E3 counts (E1d secondary).

## Limits known in advance

- `odaiin` has about 58 tokens (47 mid-line, 2 paragraph-final): E1d and E3 have little power; the PC-PERIOD `PAR` plant (about 74 paragraph ends) shows what a detectable marker looks like.
- Slot-2 and closer tables are sparse; G statistics are judged only against their own permutation nulls, never against chi-square tables.
- A positive result is a structural regularity only. It would not show what any slot, cycle or closer means.

## Outputs

`scripts94/common94.py`, `scripts94/941_run.py` (controls first, then Voynich), `scripts94/942_verdict.py`; numbers in `results94/` (one JSON per corpus, `verdict.json`, `tables.md`); report `scripts94/REPORT94_OPENER_SLOTS_CLOSERS.md`.
