> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 62: d / one-loop gallows / two-loop gallows as unit signs of increasing denomination (text side)

Preregistered in `scripts62/PREREG62_DENOMINATIONS.md` (PR #263, merged before any measurement). Refs #170 #111 #169. Corpus 10b. Round 61 did the shape side. This round looks only at the text and quantity side.

## Verdict

**Not supported.** The positive control and the simulated recipe text pass all three gated predictions. The Voynich text passes none of them.

- **P1b, concentration in recipe sections:** fails. Unit-class words (any word with `d` or a gallows) are no more common on pharmaceutical and stars pages than elsewhere (66.1% vs 66.5%, p 0.59). `d`-words are *less* common there (18.5% vs 22.3%, ratio 0.83, z -2.4, p 0.99). The same holds within Currier A and within Currier B.
- **P2, larger before smaller within a line:** fails. In the recipe-like sections, pairs run small-before-large slightly more often than chance (S -0.041, z -3.3, p 0.999).
- **P3, quantity slot:** fails. Words of each tier have neighbours that are only slightly more predictable than under a shuffle (normalised gain 0.019-0.022). Randomly chosen non-unit words of the same frequency do as well or better (comparator p 0.29 / 0.90 / 0.79). In the control, the unit signs have gains of 0.51-0.57 against comparators at 0.11-0.12.

Holm across P1b(i), P1b(ii), P2 and P3 gives adjusted p = 1.0 for all four. No value, unit or meaning is assigned to `d`, `k`/`f` or `t`/`p`.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

He reads `d` (the 8) as a unit sign. He reads `f` (8 + stem + hook) and the flourished `p` (two 8s sharing a base, plus stem and flourish) as higher denominations. He links them to the apothecary signs: dram ʒ (a capped 3, which looks like an open 8), ounce ℥ (the dram plus an extra stroke) and pound ℔. The apothecary scale: 20 grains = 1 scruple, 3 scruples = 1 dram, 8 drams = 1 ounce, 12 ounces = 1 pound.

## Classes

Each word gets a tier, the highest of the glyphs it contains:

| Tier | Glyphs | The project owner's reading |
|---|---|---|
| 1 | `d` | the unit |
| 2 | one-loop gallows `k`, `f`, `ckh`, `cfh` | higher |
| 3 | two-loop gallows `t`, `p`, `cth`, `cph` | highest |

Two variants were also run: *plain*, where bench gallows do not count, and *exclusive*, where words mixing tier families are dropped.

The recipe-like sections are pharmaceutical and stars (the "recipes" quires).

## Controls

**Positive control.** Nicholas Culpeper, *Pharmacopoeia Londinensis, or The London Dispensatory* (London 1653). This is the EEBO-TCP Phase 1 transcription A35381 (CC0, https://github.com/textcreationpartnership/A35381), the London College's antidotary in English with Culpeper's commentary.

- **Text used:** its catalogue of simples (32 printed pages, lists of herbs and roots by property, 26,312 tokens) and its catalogue of compounds (103 pages, the recipes, 92,230 tokens).
- **Unit signs:** the unit words were turned into sign tokens: pound → ℔, ounce → ℥, drachm/dram → ʒ, scruple → ℈, grain → gr.
- **Lines:** pseudo-lines of 10 tokens. This is the mean line length of the Voynich recipe-like sections.
- **Why this text:** no machine-readable public-domain medieval Latin antidotarium with the signs kept as characters was found (see Limits).

**Pipeline check.** A simulated recipe text on the Voynich skeleton: "ingredient UNIT NUMBER" entries, with compound quantities written largest unit first.

**Standard controls.** Bede, Dante and substitution-encrypted Bede, each laid on the Voynich skeleton with pages mapped back to their Voynich section. Each gets three letters matched to the Voynich word shares of 32.1% / 29.2% / 16.8%: Bede n/o/l, Dante o/i/t. Also the Timm-style fake and the within-page shuffled Voynich.

| Gated prediction | Culpeper (positive) | Simulation | Bede | Dante | enc. Bede | Timm | shuffled V. | **Voynich** |
|---|---|---|---|---|---|---|---|---|
| P1b, all unit tokens | ratio 14.6, z 7.6, **p 0.0001** | ratio 2.9, **p 0.0001** | p 0.60 | p 0.09 | p 0.60 | p 0.99 | p 0.59 | **p 0.59** |
| P1b, tier 1 (`d`) | (n/a) | (n/a) | p 0.33 | p 0.29 | p 0.33 | p 0.018 | p 0.99 | **p 0.99** |
| P2, larger first | S +0.203, z 3.6, **p 0.0003** | S +0.157, **p 0.0001** | p 0.76 | p 0.95 | p 0.76 | p 0.22 | p 0.41 | **p 0.999** |
| P3, slot | ʒ ℥ ℔ all pass (Holm 0.006) | U1-U3 pass | **tiers 2, 3 pass** | none | **tiers 2, 3 pass** | none | none | **none** |

How the controls behaved:

- **The positive controls passed every gate**, so every prediction was applied to Voynich and none is uninformative.
- **Bede and encrypted Bede pass P3.** These are words containing `o` and words containing `l`, and their neighbours are more predictable than those of random other words (comparator p 0.001). So P3 is **not specific** in a real language: a letter class can pick out grammatically skewed words. A Voynich P3 pass would therefore have been labelled "not specific". It does not change the verdict, because Voynich fails P3. Encrypted Bede equals Bede exactly, as expected for a letter bijection with matched letters.
- **Timm's `d`-words** lean towards recipe pages (p 0.018), which does not reach 0.01.
- **No other false passes.**

## Tables

### P1a: frequencies (descriptive)

| Text, region | tier 1 | tier 2 | tier 3 | unit-class share of tokens |
|---|---|---|---|---|
| Culpeper compounds | ʒ 960 | ℥ 1,008 | ℔ 599 | 3.0% (plus ℈ 118, gr 76) |
| Culpeper simples | ʒ 43 | ℥ 3 | ℔ 0 | 0.2% |
| Voynich recipe-like (pharma + stars) | 2,592 | 4,378 | 2,272 | 66.1% |
| Voynich other sections | 4,696 | 5,714 | 3,612 | 66.5% |
| Voynich pharmaceutical | 457 | 727 | 246 | 61.1% |
| Voynich stars | 2,135 | 3,651 | 2,026 | 67.1% |
| Voynich herbal | 2,524 | 2,842 | 2,042 | 64.1% |

What the frequencies show:

- **In the real recipe book the units are a small, recipe-bound minority.** They are 3% of tokens, 15 times denser in the recipes than in the simples. Their order is not strictly "smaller is more frequent": ounces ≈ drams > pounds, and scruples and grains are rare.
- **The Voynich classes cover two thirds of all words in every section.** At word level tier 2 is the most common tier, not `d`. At glyph level, `d` 11,603 > one-loop 10,334 > two-loop 5,927 book-wide, but that is a letter-frequency fact with no recipe context.

### P1b: concentration (page-label permutation, 10,000)

| Statistic | share on recipe-like pages | share on other pages | ratio | z | p (enrichment) |
|---|---|---|---|---|---|
| all unit-class (gated) | 0.661 | 0.665 | 0.99 | -0.23 | 0.59 |
| `d` (tier 1) (gated) | 0.185 | 0.223 | 0.83 | -2.40 | 0.99 |
| tier 2 | 0.313 | 0.271 | 1.16 | +2.41 | 0.0065 |
| tier 3 | 0.162 | 0.171 | 0.95 | -0.77 | 0.77 |
| Currier A only, all | 0.616 | 0.592 | 1.04 | +1.06 | 0.15 |
| Currier A only, `d` | 0.179 | 0.202 | 0.89 | -1.27 | 0.89 |
| Currier B only, all | 0.674 | 0.716 | 0.94 | -2.63 | 0.996 |
| Currier B only, `d` | 0.187 | 0.239 | 0.78 | -2.62 | 0.996 |
| plain `d` | 0.191 | 0.233 | 0.82 | -2.57 | 0.996 |

The tier-2 excess (p 0.0065) is not gated. It is the one-loop gallows, including `ckh`, which round 38 already found enriched on pharmaceutical pages, and here it is diluted by stars.

### P2: order within a line (within-line shuffle)

| Scope | lines | desc (larger first) | asc | S | z | p (S > null) |
|---|---|---|---|---|---|---|
| recipe-like, gated (10,000) | 1,269 | 8,630 | 9,374 | -0.041 | -3.3 | 0.999 |
| whole book | 3,620 | 20,590 | 20,412 | +0.004 | +0.55 | 0.29 |
| recipe-like, adjacent pairs only | n/a | 1,690 | 1,772 | -0.024 | n/a | 0.98 |
| recipe-like, plain | 1,249 | 7,826 | 8,441 | -0.038 | -2.9 | 0.999 |
| recipe-like, exclusive | 1,214 | 5,856 | 6,059 | -0.017 | -1.1 | 0.87 |
| herbal | 1,348 | 6,016 | 5,138 | +0.079 | +5.2 | 0.0005 |
| pharmaceutical | 204 | 1,580 | 1,262 | +0.112 | +3.3 | 0.001 |
| stars | 1,065 | 7,050 | 8,112 | -0.070 | -5.1 | 1.0 |
| biological | 671 | 3,937 | 3,866 | +0.009 | +0.46 | 0.33 |

Culpeper compounds: 210 desc vs 139 asc, S +0.203, p 0.0003.

The pooled recipe-like scope fails because the two recipe-like sections point in opposite directions. Pharmaceutical (Currier A) runs larger-first. Stars (Currier B) runs smaller-first, about as strongly. The non-recipe herbal section runs larger-first as strongly as pharmaceutical.

**Exploratory, not preregistered** (`625_p2_exploratory.py`, `results62/p2_exploratory.json`): dropping paragraph-initial words, or whole paragraph-first lines, leaves the picture unchanged:

| Section | S without paragraph-first lines | p |
|---|---|---|
| herbal | +0.060 | 0.0005 |
| pharmaceutical | +0.101 | 0.005 |
| stars | -0.105 | 1.0 |

So the within-line order of gallows and `d` follows Currier language (A versus B), not recipe versus non-recipe pages. It is not the paragraph-initial gallows effect.

### P3: neighbour closedness (1,000 shuffles; 1,000 frequency-matched comparators)

| Class | tokens | closed side | H_obs | H_shuffle | gain g | shuffle z | comparator mean / 99th pct | p_comp | pass |
|---|---|---|---|---|---|---|---|---|---|
| Culpeper ʒ | 1,003 | previous | 3.01 | 6.81 | 0.558 | 46 | 0.113 / 0.290 | 0.004 | yes |
| Culpeper ℥ | 1,011 | previous | 2.89 | 6.74 | 0.572 | 45 | 0.114 / 0.283 | 0.005 | yes |
| Culpeper ℔ | 599 | previous | 3.10 | 6.40 | 0.515 | 37 | 0.121 / 0.375 | 0.002 | yes |
| Voynich tier 1 (`d`) | 7,288 | previous | 9.49 | 9.68 | 0.019 | 6.8 | 0.016 / 0.026 | 0.29 | no |
| Voynich tier 2 | 10,092 | next | 9.47 | 9.69 | 0.022 | 9.2 | 0.026 / 0.032 | 0.90 | no |
| Voynich tier 3 | 5,884 | next | 9.52 | 9.70 | 0.019 | 6.0 | 0.025 / 0.042 | 0.79 | no |

In Culpeper, the word before a unit sign comes from a small set ("a", "two", "one", "three", "six"...), which is the numeral slot. The Voynich classes show only the general word-order dependence that every Voynich word class has, and no more than random tier-0 word sets of the same size. The open-side variety (type/token ratio) is close to the comparators in both texts:

| Text | Open-side type/token ratio | Comparators |
|---|---|---|
| Voynich | 0.34 / 0.28 / 0.36 | 0.31 / 0.30 / 0.35 |
| Culpeper | 0.24-0.29 | 0.34-0.39 |

### P4: composite forms where a larger amount is expected (descriptive)

| Text | Measure | Value | Rest |
|---|---|---|---|
| Voynich | tier 3 among paragraph-initial words | 48.0% (355/740) | 16.1% |
| Voynich | tier 3 as the first unit-class word of a paragraph | 50.9% | 24.5% later (p_info 0.0001) |
| Voynich | tier 3 among line-initial words that are not paragraph-initial | 13.6% | 16.4% internal |
| Culpeper | ℔ as the first unit token of a recipe unit | 27.6% | 19.9% later (p_info 0.0001) |

So both texts put the largest class first more often. But the Voynich effect is the long-known paragraph-initial gallows: the decorated `p`/`t` that opens a paragraph. It does not continue to the start of other lines, and this test cannot separate "larger amount first" from "decorated first letter".

## Limits

- **The positive control is 17th-century English, not a 15th-century Latin antidotarium with signs.** The units are words turned into tokens, and English puts the number before the unit. The Countess of Kent (TCP A47264) writes units as words, and Celsus (`data38/`) has essentially one denomination. The Antidotarium Nicolai, Circa instans and Macer were not found as public-domain machine-readable transcriptions with the signs kept. P3 is symmetric in direction, so number-before versus number-after does not matter, but the line layout and genre do differ.
- **The Voynich unit classes are word-level.** A real sign is a standalone token, while `d` and the gallows sit inside words. A hypothetical system where a sign is fused into a word cannot be told apart from ordinary spelling by these tests. All the tests can say is that the words carrying these glyphs show none of the distribution of unit signs.
- **The stars section is taken as recipe-like by convention ("recipes").** Pharmaceutical alone is small (2,339 tokens). Per-section numbers are given above, and pharmaceutical alone also shows `d` depletion (19.5%).
- **P3's comparator is not specific in real language.** Bede passes it with letter classes. This only matters for a pass.
- **Round 61's shape result is independent of this round.** Round 61 found that f/p were not shown to be an 8 plus a staff.

## Deviations

None from the preregistered tests. Two additions:

1. **P3 scope.** The preregistration left the P3 scope implicit. It was run on the whole text for every corpus (Voynich book-wide, both Culpeper catalogues).
2. **Exploratory P2 script.** `625_p2_exploratory.py` was added after the gated run, and is labelled exploratory.

## Files

| File | What it does |
|---|---|
| `scripts62/620_fetch_culpeper.py` | fetches TCP A35381 into `data62/raw/` (not in git; CC0, re-fetchable) |
| `scripts62/621_build_culpeper.py` | builds `data62/culpeper_tokens.json` |
| `scripts62/common62.py` | tiers, corpora, the tests |
| `scripts62/622_controls.py` | positive control and simulation, written to `results62/controls_positive.json` |
| `scripts62/623_voynich.py` | Voynich and standard controls, written to `results62/voynich.json` and `results62/standard_controls.json` |
| `scripts62/624_verdict.py` | written to `results62/verdict.json` |
| `scripts62/625_p2_exploratory.py` | written to `results62/p2_exploratory.json` |

Symbol Lab: not built here. Round 61 added the handwritten apothecary set (`apothecary_handwritten`, `data61/apothecary_hand/`), and typeset signs are in `data32/apothecary/`.
