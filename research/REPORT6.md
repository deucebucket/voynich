> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 6 — Ludling transforms: is it Pig Latin in made-up symbols?

The project owner's question: [project hypothesis, see Research Questions in the ledger] This round tests exactly
that. Take the two standing candidate plaintexts from rounds 1–4, Latin
(Bede) and Italian (Dante), mangle each with a ludling (a word-game
transform), then stamp the result with one fixed monoalphabetic substitution
(the "made-up symbols" layer), and measure everything with the rounds 1–3
metric definitions.

Script: `scripts6/60_ludling.py`. Results: `results6/ludling.json`.

## Method

Transforms applied word by word (vowel set aeiou; text is lowercase):

- **pig_latin** — move the initial consonant cluster to the end, append
  "ay"; vowel-initial words just get "ay".
- **suffix_only** — append "ay" to every word, no onset move. This is Pig
  Latin's tail with the move removed, to separate the two effects.
- **onset_only** — move the initial consonant cluster to the end, no suffix.
- **rev_glyphs** — reverse each word's letters (a known simple trick,
  included as a cousin; rounds 3 and 5 tested reversal at stream level,
  this is the per-word form under the same battery).
- **identity** — baseline, cipher only, as the machinery check.

Cipher: one fixed random permutation of the 23-letter alphabet shared by
both corpora, seed 20261117, the same cipher for every transform and both
languages. Round 2 proved the behavioral metrics are substitution-invariant;
the script asserts this numerically for every transform (all reported
metrics identical before and after the cipher, to every printed digit), so
nothing below can be rescued or damaged by the symbol layer. Blocks and
adjacency follow round 3: Latin in fixed 10-sentence blocks, Italian in
stanzas, Voynich by page. Word length is in glyph units.

Machinery validation: the identity rows reproduce round 3's ROW numbers
exactly (Latin H2 3.485, diversity 0.900, one-edit 0.20%; Italian H2 3.392,
diversity 0.807, one-edit 2.41%), and the Voynich row reproduces the
published actuals (length 4.29, H2 2.622, diversity 0.972, one-edit 4.57%,
top word-final glyph 0.403).

## Pre-registered reading (stated before the run)

Pig Latin lengthens every word (the "ay" alone adds 2; Latin 6.13 in round 1
→ ~7.5+) and stamps one universal tail on ~100% of words. Voynich words are
SHORTER than Latin's (4.29) and its commonest ending (glyph *y*) covers only
~40% of words. If the numbers land as predicted, pig-latin-of-Latin and
pig-latin-of-Italian are dead on length and endings alone, before the deeper
stats are even consulted.

## Results

| corpus / transform | mean len | median | H1 | H2 | neighbor div | one-edit | final-glyph top-1 | final-glyph top-5 |
|---|---|---|---|---|---|---|---|---|
| **Voynich (actual)** | **4.29** | 4 | 3.975 | **2.622** | **0.972** | **4.57%** | **0.403** | **0.902** |
| Latin identity | 6.07 | 6 | 3.948 | 3.485 | 0.900 | 0.20% | 0.182 | 0.709 |
| Latin pig_latin | 8.07 | 8 | 3.847 | 2.982 | 0.900 | 0.29% | **1.000** | 1.000 |
| Latin suffix_only | 8.07 | 8 | 3.847 | 3.011 | 0.900 | 0.20% | **1.000** | 1.000 |
| Latin onset_only | 6.07 | 6 | 3.948 | 3.506 | 0.900 | 0.29% | 0.134 | 0.523 |
| Latin rev_glyphs | 6.07 | 6 | 3.948 | 3.503 | 0.900 | 0.20% | 0.108 | 0.466 |
| Italian identity | 3.86 | 3 | 3.944 | 3.392 | 0.807 | 2.41% | 0.212 | 0.802 |
| Italian pig_latin | 5.86 | 5 | 3.654 | 2.680 | 0.804 | 2.54% | **1.000** | 1.000 |
| Italian suffix_only | 5.86 | 5 | 3.654 | 2.684 | 0.807 | 2.41% | **1.000** | 1.000 |
| Italian onset_only | 3.86 | 3 | 3.944 | 3.478 | 0.804 | 2.54% | 0.113 | 0.413 |
| Italian rev_glyphs | 3.86 | 3 | 3.944 | 3.425 | 0.807 | 2.41% | 0.119 | 0.470 |

Length distributions are in the JSON. The shape matters: Pig Latin shifts
the plaintext's whole distribution rigidly by +2 (Latin median 6 → 8,
Italian 3 → 5). Voynich's distribution is a tight bell peaking at 4–5
glyphs with 78.9% of words at length ≤5; pig-latin Latin puts only 22.6%
of words there, pig-latin Italian 51.8%.

## Verdicts

**(a) Pig Latin, full: DEAD, twice over, on the pre-registered grounds.**
Length: +2.00 exactly on both languages. Latin lands at 8.07, nearly double
Voynich's 4.29; Italian lands at 5.86, still over a third too long, and
Italian was already shorter than Voynich before the transform. Endings:
100% of words end in the same glyph, the cipher image of the *y* in "ay"
(final-bigram top-1 share is also 1.000; every word ends in the same two
glyphs). Voynich's commonest ending covers 40.3% of words. A universal tail
is the loudest possible fingerprint and Voynich does not have it. The
deeper stats agree: one-edit adjacency 0.29% (Latin) / 2.54% (Italian)
against Voynich's 4.57%, diversity stuck at the plaintext baselines.

**(b) Suffix only: DEAD, same two kills.** It is Pig Latin's tail without
the move, and it produces the identical length and the identical 100%
ending monoculture. Whatever in Pig Latin could have hidden in Voynich
would have had to be the move alone, which is (c).

**(c) Onset move only: DEAD on profile.** Length is the one test it
survives, and only against Italian (3.86, unchanged, vs Voynich 4.29;
against Latin it stays 6.07, too long). Everything else points the wrong
way: moving onsets to the end makes endings LESS concentrated, not more
(top-1 0.113–0.134, top-5 0.413–0.523), while Voynich's endings are the
most concentrated in the table after the artificial tails (0.403 / 0.902).
H2 stays at 3.48–3.51 against Voynich's 2.62. The move redistributes a
real language's endings; Voynich's ending system is built differently.

**(d) Reversed word glyphs: DEAD.** Endings become the plaintext's
initial-letter distribution (top-1 0.108–0.119), nowhere near Voynich's
0.403, and H2 rises slightly under reversal (3.503 / 3.425 vs baselines
3.485 / 3.392), the same forward-direction signature rounds 3 and 5 found
at stream level.

**The family verdict, which is the part that generalizes.** Every
transform in the table leaves neighbor diversity exactly at the plaintext's
baseline: 0.900 for every Latin row, 0.804–0.807 for every Italian row.
That is not a coincidence of these four transforms. A ludling rewrites
words one at a time; it never touches which words sit next to which, so it
inherits the plaintext's neighbor statistics wholesale. Voynich's 0.972,
the round-2 anomaly, is unreachable by ANY per-word mangling of Latin or
Italian, Pig Latin or otherwise. The same holds for one-edit adjacency: no
transform manufactures it (best case 2.54%, Italian onset/pig, against
4.57%), consistent with round 3's side finding that the one-edit families
are a property of Voynich's word stock itself.

## Artifact flag (required honesty)

Pig-latin Italian H2 = 2.680 sits close to Voynich's 2.622, and Latin's
drops from 3.485 to 2.982. This is NOT a match. It is the universal "-ay"
tail mechanically lowering conditional entropy: suffix_only, which does
nothing but glue the tail on, produces the same drop (Italian 2.684, Latin
3.011) with no onset move at all. The low H2 arrives packaged with a 100%
single-ending share and +2 word length, both falsified outright. A number
that only appears alongside two disproven fingerprints is an artifact of
the tail, not evidence.

## Scope

Pig Latin's two kills are intrinsic to the transform, not to the test
languages: any plaintext at all comes out exactly 2 letters longer per word
with one universal ending, and Voynich is shorter than its candidate
plaintexts with a 40% top ending. The diversity kill is plaintext-dependent
in form but broad in practice: it rules out ludlings of Latin and Italian,
the candidates rounds 1–4 left standing, and any other plaintext would
still bring its own diversity with it; no corpus in any round, real or
transformed, has produced 0.972 except Voynich and its own shuffle.

**Bottom line for the project owner:** yes, we are sure. It is not Pig Latin, not its
tail alone, not its move alone, and not letters-backwards, in made-up
symbols or out of them. The less likely options are now tested options, and the
cipher layer cannot save any of them, because the symbol swap provably
changes none of the numbers that kill them.
