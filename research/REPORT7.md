> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 7 — The Affix System: Are There Common Symbols Stuck Onto Many Words?

**The project owner's question:** [project hypothesis, see Research Questions in the ledger]

**Short answer: yes. Massively.** Voynich words carry a small inventory of recurring
beginnings and endings at a concentration no control text comes close to. The top 5
two-glyph suffixes alone cover **61.4%** of all word tokens; the single suffix `-dy`
ends **18.25%** of all words. That part of the hunch is confirmed beyond argument.

But the strip test (section 3) then asks the pig-latin-shaped follow-up: if those
beginnings and endings are an encoding layer stuck onto ordinary words, peeling them
off should leave ordinary-word cores. It doesn't. Peeling them off leaves 1.7-glyph
stubs, and the identical peel applied to Latin leaves 4.0-letter stems that behave
exactly like Latin. The affixes are not a layer over the words. They are most of
the word.

Data: `data/corpora2.json` (ZL transliteration, EVA glyph units; Bede Latin; Dante
Italian; round-1 generated fake; shuffled Voynich). Scripts: `scripts7/70_affixes.py`,
`scripts7/71_strip.py`. Results: `results7/affixes.json`, `results7/strip.json`.
Lengths below count **glyph units**, so the 2-glyph prefix written "qok" is the
unit pair qo+k, and "che" is ch+e.

## Predictions registered before the numbers

1. **P1.** Voynich affix concentration at lengths 2–3 will far exceed Latin and
   Italian (real affixes exist there too, but spread thinner).
2. **P2.** A greedy template inventory (prefix + core + suffix, nonempty core) will
   reach 80% and 95% token coverage with a much smaller inventory for Voynich
   than for Latin.
3. **P3 (the strip test, two-way).** If stripping Voynich's learned affixes moves
   its cores toward language values while Latin's cores stay language-like under
   the same procedure, an affix/verbose encoding of something language-like stays
   alive. If Voynich's cores stay as anomalous as its whole words — or if the
   "improvement" is reproduced by the shuffled control, which would make it a
   mechanical artifact — the affixes are part of the generative recipe.
4. **P4.** Positional boundness (how locked each glyph is to word-initial, -medial,
   or -final position) will be far higher in Voynich than in Latin/Italian letters.

## Section 1 — Prefix and suffix inventories

Cumulative token coverage of the top 5 affixes, all words (share of tokens whose
word carries that beginning/ending; denominators are tokens long enough to carry it):

| Affix | Voynich | Latin | Italian | Fake |
|---|---|---|---|---|
| Suffix, 1 glyph, top 5 | **90.2%** | 70.9% | 80.2% | 37.2% |
| Suffix, 2 glyphs, top 5 | **61.4%** | 30.9% | 17.8% | 5.0% |
| Suffix, 3 glyphs, top 5 | **38.9%** | 11.0% | 13.3% | 1.7% |
| Prefix, 1 glyph, top 5 | **69.3%** | 46.6% | 47.0% | 40.0% |
| Prefix, 2 glyphs, top 5 | **35.0%** | 20.7% | 21.5% | 4.9% |
| Prefix, 3 glyphs, top 5 | **16.9%** | 9.9% | 14.5% | 1.6% |

Top 15 instead of top 5 widens the same gap (2-glyph suffixes: Voynich 85.2%,
Latin 55.1%, Italian 42.2%, fake 12.8%).

**Voynich's top suffixes (2 glyphs):** dy 18.25%, in 15.94%, ey 10.75%, ol 8.97%,
ar 7.50%, or 5.79%, al 5.66%, am 2.09%, ky 1.98%, ir 1.68%.
**Voynich's top suffixes (3 glyphs):** iin 12.56%, edy 12.36%, eey 5.64%, ain 4.92%,
ody 3.39%, eol 2.39%, dar 2.17%.
**Voynich's top prefixes (2 glyphs):** qo+k 8.34%, ch+e 7.64%, ok 6.82%, da 6.26%,
ot 5.92%, sh+e 5.05%, ch+o 4.55%, ol 4.37%.
**Voynich's top prefixes (3 glyphs):** qo+k+e 4.13%, dai 3.97%, qo+k+a 3.04%,
oke 3.01%, ote 2.74%, oka 2.60%, ota 2.29%.

Latin's real morphology is visible in its lists (suffixes -s, -m, -t, -um, -us, -is,
-am, -em; the enclitic -que family in 3-glyph prefixes) — and it still concentrates
at roughly half Voynich's rate at length 2 and a third at length 3.

**Artifact check (short words):** restricting to words of ≥3 glyphs does not soften
the result — Voynich's top-5 2-glyph suffix coverage *rises* to 64.1% (Latin 33.6%,
Italian 22.6%, fake 5.4%). The concentration is not a short-word illusion.

**The fake is the outlier at the bottom on every row.** The round-1 self-copying
generator produces Voynich-like word shapes but essentially no affix system: its
beginnings and endings are near-uniform. Whatever produced the real text glued a
small set of endings onto words far more systematically than that generator does.

**P1: CONFIRMED.**

## Section 2 — Template coverage (greedy prefix + core + suffix)

Three criteria were run. Two are flagged as weak before the numbers:

- **Lenient, lengths 1–3** (either side suffices): near-trivial. A single common
  letter "decomposes" any word it touches, so Voynich reaches 95% token coverage
  with 10 affixes and Latin with 11. **Artifact; not evidence for anything.**
- **Strict** (both a prefix and a suffix, combined shorter than the word): the
  greedy inventories came out 37–40 of 40 length-1 affixes in *every* corpus, so
  this mostly re-measures initial/final letter concentration. Voynich is faster
  (59.7% / 80.7% / 87.0% at caps 10/20/40; 80% reached at 20 affixes) than Latin
  (30.8% / 68.3% / 88.0%; 80% at 26) and Italian (28.8% / 55.8% / —; never reaches
  80%, ceiling 65.3%), but treat as secondary evidence only.
- **Lenient, lengths 2–3** (either side, real affix-sized chunks only): the
  discriminating run.

Lenient 2–3 results, token coverage at inventory caps:

| Corpus | @10 | @20 | @40 | Size at 80% | Ceiling |
|---|---|---|---|---|---|
| Voynich | **70.4%** | **79.8%** | **85.1%** | **21** | 87.2% (@185) |
| Latin | 43.5% | 59.0% | 75.4% | 52 | 88.0% (@169) |
| Italian | 26.3% | 39.4% | 54.0% | never | 65.3% (@163) |
| Fake | 7.9% | 13.6% | 23.0% | never | 74.8% (@265) |

Type coverage at cap 40 tells the same story (Voynich 89.7%, Latin 87.0%, Italian
75.5%, fake 29.2%): with just 40 two/three-glyph beginnings and endings, nearly
nine of every ten distinct Voynich word *types* decompose into affix + core.

**P2: CONFIRMED at 80%, CORRECTED at 95%.** No corpus reaches 95% under either
discriminating criterion. Voynich's template coverage saturates at ~87%: about 13%
of tokens resist decomposition, mostly words too short to host the template plus a
residue of off-template forms. The decomposition is implausibly clean and small
compared to real morphology — but it is not total.

(Sections 1, 2, and 4 return identical numbers for shuffled Voynich, as they must:
it is the same word multiset in a different order. That is a sanity check on the
code, and it marks exactly what these sections measure — word-form structure only.)

## Section 3 — The strip test (decisive)

Procedure: learn each corpus's top 15 prefixes + top 15 suffixes by token coverage
(Voynich's learned set: prefixes o, ch, qo, d, sh, qok, che, ok, da, ot, a, y, she,
cho, ol; suffixes y, dy, n, l, in, r, iin, edy, ey, ol, ar, or, al, eey, ain). Strip
the longest matching prefix, then the longest matching suffix, each strip leaving
at least 1 glyph of core. Recompute the round 1–2 statistics on the core stream.
Latin and Italian are stripped with *their own* learned affixes as method controls.

| Corpus | Mean len, words → cores | Types, words → cores | H2 | Neighbor diversity | One-edit adjacency |
|---|---|---|---|---|---|
| Voynich | 4.29 → **1.67** | 8065 → 3268 | 2.622 → 3.780 | 0.972 → 0.853 | 4.54% → **44.72%** |
| Latin | 6.07 → 4.04 | 11307 → 8071 | 3.485 → 3.586 | 0.900 → 0.900 | 0.20% → 5.58% |
| Italian | 3.86 → 2.36 | 6937 → 4336 | 3.392 → 3.610 | 0.811 → 0.727 | 2.32% → 22.62% |
| Fake | 5.02 → 3.40 | 20335 → 12643 | 3.890 → 3.883 | 1.000 → 0.955 | 6.60% → 22.61% |
| Shuffled V. | 4.29 → 1.67 | 8065 → 3268 | 2.687 → 3.811 | 1.000 → 0.833 | 3.37% → 43.74% |

The strip touches 93.9% of Voynich tokens (both sides on 57.0%) and 98.1% of Latin
tokens (both sides 66.6%) — the procedure is comparably aggressive on both.

Read it against the pre-registered rule:

1. **The surface moves the "right" way, and the control kills it.** Voynich's core
   H2 (3.78) and diversity (0.853) land in the Latin/Italian band. But the shuffled
   control's cores land in the same place (3.81, 0.833) with the same stub lengths.
   The shift is produced by per-word stripping plus type collapse (8065 → 3268
   types mechanically forces more repeated neighbors), independent of what the
   words are or what order they come in. It certifies nothing about content.
2. **The cores are stubs, and the one-edit rate proves it.** Voynich's "cores"
   average 1.67 glyphs — the learned affixes are ~61% of the average word's glyphs
   (2.62 of 4.29). Adjacent cores sit one edit apart 44.7% of the time, which is
   what 1–2-glyph strings do combinatorially, not what stems do. The ≥3-glyph
   variant is the same: cores of originally ≥3-glyph words average 1.77 glyphs
   with 39.5% one-edit adjacency.
3. **The method control behaves the opposite way.** Stripping Latin's real affix
   system leaves 4.04-letter stems whose H2 (3.586 vs 3.485) and neighbor diversity
   (0.900 vs 0.900) are essentially unchanged and whose one-edit rate stays low
   (5.58%; ≥3-glyph variant: 4.46-letter cores, 2.43%). Peeling a real affix layer
   off a real language leaves words. Peeling Voynich leaves almost nothing.

**P3 verdict: the affix/verbose-encoding reading fails its controls.** The
beginnings and endings are not a removable code layer wrapped around language-like
cores. They are constitutive of the word forms — part of the recipe that builds
the words, whatever that recipe is. This closes, with a direct measurement, the
"affix system" door round 1 had to leave open: an affix layer *of this shape*
cannot be hiding ordinary Latin- or Italian-like text, because there is no room
inside these words for that text to live.

## Section 4 — Positional glyph profile

Share of each glyph's occurrences that are word-initial / -medial / -final
(length-1 words counted as initial). Voynich's top glyphs:

| Glyph | Initial | Medial | Final |
|---|---|---|---|
| qo | **99.4%** | 0.5% | 0.1% |
| n | 0.0% | 1.5% | **98.4%** |
| i | 0.1% | **99.7%** | 0.1% |
| e | 0.7% | **98.8%** | 0.5% |
| y | 11.1% | 2.8% | **86.1%** |
| r | 7.0% | 18.0% | **75.0%** |
| ch | **70.4%** | 29.5% | 0.1% |
| a | 14.6% | 84.8% | 0.6% |
| k | 12.5% | 86.7% | 0.8% |
| o | 43.9% | 50.7% | 5.4% |
| l | 13.7% | 31.8% | 54.5% |
| d | 26.3% | 69.1% | 4.7% |

Position-boundness index (occurrence-weighted mean of each glyph's largest
position share, glyphs with ≥50 occurrences): **Voynich 0.788**, Latin 0.690,
Italian 0.557, fake 0.627.

Latin's most position-bound common letters are u (87.0% medial) and i (75.7%
medial); no common Latin or Italian letter approaches qo (99.4% initial), n (98.4%
final), or i (99.7% medial). Several Voynich glyphs are effectively single-position
symbols: qo is a word-opener, n is a word-closer, i and e are word-interior only.
That is the microscopic version of the affix system: the inventory itself is
position-sorted, which is why the beginnings and endings in section 1 are so
concentrated.

**P4: CONFIRMED for Voynich and Italian; Latin higher than predicted** (0.690 vs
the ≤0.55 guess — Latin letters carry real positional tendencies), still well
below Voynich, and with no single letter bound the way qo, n, and i are.

## Plain verdicts

1. **The project owner's question, answered directly: yes.** Common symbols are affixed to
   many words, at a concentration roughly double Latin's and triple Italian's at
   affix-sized lengths, and an order of magnitude beyond the generated fake.
   Five suffixes cover three-fifths of the book.
2. **The affix system is real structure, not an artifact** of short words, of the
   counting method, or of word order (it survives the ≥3-glyph restriction and is
   a property of the word multiset itself).
3. **It is not an encoding layer.** The strip test's pre-registered "stays alive"
   outcome did not occur: the apparent normalization of the cores is reproduced
   by the shuffled control, and the cores themselves are 1.7-glyph stubs with a
   44.7% one-edit adjacency, where the same surgery on Latin leaves intact,
   language-like stems. There is no ordinary text hiding under the affixes,
   because the affixes are most of the text.
4. **The fake fails this round too.** The round-1 generator does not reproduce
   the affix concentration or the positional binding. Voynich's word-building
   recipe — small position-sorted inventory, heavy beginnings and endings, thin
   cores — is a specific, measurable system that the self-copying model does not
   have. Naming that system is not the same as naming a language, and no meaning,
   decipherment, or plaintext is claimed anywhere in this round.
