> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 25 preregistration: muting one symbol at a time

Written 2026-11-21, before any round-25 Voynich number. Deviations after the first Voynich run go in a dated "Deviations" section with the reason.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Question

Is any single Voynich glyph type behaving like a linker or punctuation mark rather than a letter? If one glyph is really a hyphen-like mark, removing it (or treating it as a break) should make the text look MORE like natural language on the existing batteries, and more so than removing any real letter does in known languages.

## Glyph inventory

EVA glyphs from the round-1 tokenizer (`cth ckh tch pch fch dch sch ch sh qo` + single letters), on corpus 10b. Every glyph type with ≥ 100 tokens is muted on its own. Rarer glyphs and the transcribers' odd-glyph codes are muted as one pooled group. `qo` is muted both as one unit and as `q` alone (round 22: `qo` is one shape).

## Muting modes (each glyph, each mode)

| Mode | What happens to every occurrence of the glyph |
|---|---|
| M1 delete | removed; the word closes up ("silent linker") |
| M2 delete mid-word only | removed only when it has glyphs on both sides in the word; word-initial and word-final copies stay |
| M3 split | treated as punctuation: removed and the word is split into two words at that point (an empty side is dropped) |
| M4 boundary | removed when word-initial or word-final only (an edge marker), kept mid-word |

## What is re-run on each muted text

1. **Language battery** (round 15b, certified): features F1-F7, F9; distance D to every language in the pool; nearest language and D/tau, tau as in 15b.
2. **Core statistics** (vstats/common4 functions, unchanged): word-level and glyph-level conditional entropy, word-length distribution, Zipf slope, type/token growth, within-line repeat/doubling rate.
3. **Round-23 sentence-frame scores** (#158), only for round-23 variants whose method passed, once round 23 is merged.

## Controls

- **Planted-linker positive control:** in Latin (Bede), Italian (Dante) and English, insert a new pseudo-glyph at random mid-word positions at the Voynich frequency of each muted glyph class (and, separately, a pseudo-glyph at word edges). The procedure must rank the planted glyph first (largest move toward the clean original) in ≥ 90% of 30 seeds, under the matching mode. If it fails, the method fails and Voynich is not run.
- **Real-letter negative control:** mute each real letter of those control texts with the same modes; record the distribution of "improvement" from deleting a real letter. A Voynich glyph counts only if its improvement is above the 95th percentile of that distribution in every control language.
- **Random-deletion null (≥ 30 seeds):** delete the same NUMBER of glyph tokens at random positions (matching the mode's position rule) from Voynich; a glyph's effect must exceed this null at z ≥ 3.
- **Shuffled and fake texts:** the same procedure on within-page shuffled Voynich and the Timm-style generator, to show what "improvement" looks like on text with no language behind it.
- **Multiple comparisons:** Holm correction across all glyph × mode tests.

## Pass rule

A glyph × mode is a **linker/punctuation candidate** if, after Holm correction, its muting (a) lowers the Voynich distance to the nearest natural language beyond the random-deletion null (z ≥ 3), (b) beats the real-letter 95th percentile in every control language, and (c) moves at least two core statistics toward the control-language range and none away by more than the null's spread. A candidate is reported as "behaves like a linker under these tests", never as a known hyphen. If no glyph passes, the report says single-glyph muting does not reveal a hidden linker, for these modes.

## Compatibility

Muting modes combine with round-23 unit choices as follows: M1-M4 apply to U1 (EVA word) and U4 (alt carving); with U2 (glyph as word) M1/M2 are run, M3/M4 are not meaningful; with U3 (word parts) all four are run. The matrix goes into `results25/compat_matrix.json` alongside round 23's.

## Compute

CPU multicore; GPU only through the project's job scheduler at lowest priority. Starts after round 23 finishes, so the two rounds do not compete for cores.
