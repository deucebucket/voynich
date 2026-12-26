> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Voynich run: what we tried, what the numbers say

First pass, run on an agent's virtual machine (Carl) on 2026-11-17/18. Data: the Zandbergen-Landini
transliteration of the whole manuscript (via Hugging Face dataset
`Ched-ai/voynich-eva`), 38,765 word tokens, 166,388 glyphs, 227 pages.
Reference texts: Bede's *Historia Ecclesiastica* (medieval Latin, control
plaintext), Caesar (Latin training bulk), Dante's *Commedia* (medieval Italian).

**No decipherment was found, and nothing below is a translation.** Where the
solver printed letter output, it is labeled SOLVER OUTPUT and shown next to its
score so you can see it is gibberish the machine settled for, not a reading.

## The short version

1. The manuscript's statistics are as strange as advertised. Its conditional
   entropy is 2.62 bits per glyph. Real Latin, encrypted or not, sits at 3.48.
   That gap is the whole ballgame, and no letter cipher closes it.
2. A substitution solver that provably works (it recovered a known key 24/24
   on a control) cannot fit the manuscript to Latin or to medieval Italian.
   Best fits score about -3.2 per character where real text scores -1.8 to -2.1.
3. The project owner's cipher-on-cipher idea was tested properly. It fails on mechanism,
   not just on fit:
   - Masonic pigpen and every letter-for-letter system are the same math as one
     substitution. Stacking two substitutions is also exactly one substitution
     (we verified the statistics come out numerically identical). Covered by
     test 2, rejected with it.
   - The second layers that are actually different (transposition, Vigenere)
     push the statistics the WRONG way: they destroy local order and raise
     entropy, while the manuscript's problem is that it has too much local
     order, not too little.
   - Side note: pigpen specifically is documented from the 1700s. The vellum is
     carbon-dated 1404-1438. Wrong century by about 300 years, on top of the math.
4. No letter-level cipher of any depth can explain the word lengths. Latin
   words average 6.13 letters with a long tail; Voynich words average 4.29
   glyphs in a tight bell (99.8% are 9 glyphs or shorter). Ciphers relabel or
   rearrange letters. They do not shorten words.
5. The one signature that points somewhere: 4.5% of adjacent word pairs in the
   manuscript differ by a single glyph edit. Encrypted Latin gives 0.2%. The
   only model family that produces that pattern at all is generated text, where
   each new word is copied from a recent word and slightly modified (the
   Timm-style null model). Our rough version of that generator reproduced the
   near-duplicate rate (6.6%, same ballpark) but not the entropy or vocabulary
   concentration, so this is "directionally supported, not demonstrated."

## Verdicts per hypothesis

| Hypothesis | Verdict | Deciding numbers |
|---|---|---|
| One substitution, Latin underneath | Rejected | Solver fit -3.24/char vs real Latin -1.77 to -2.07; solver recovered the control key 24/24, so the test itself works |
| One substitution, medieval Italian underneath | Rejected | Fit -3.20/char vs real Italian -1.91 |
| Pigpen / Masonic / any letter-for-letter second layer | Rejected (same class as one substitution) | Substitution composed with substitution is a substitution; identical statistics, verified numerically |
| Two substitutions stacked | Rejected | Stats numerically identical to one substitution (H2 3.481 both) |
| Substitution + transposition | Rejected | H2 rises to 3.84-3.94 (Voynich: 2.62); word types explode to 23,196; positional rules flatten |
| Vigenere / polyalphabetic layer | Rejected | H1 flattens to 4.44, H2 rises to 4.20; wrong direction on every metric |
| Generated text (Timm-style self-citation) | Not ruled out; only live candidate tested | Near-duplicate adjacent rate: Voynich 4.5%, generator 6.6%, every encrypted-Latin control ~0.2%. Generator missed on entropy (3.89 vs 2.62) and vocabulary, so not proven |
| Verbose / syllabic / shorthand / codebook systems | Untested by design | A letter solver cannot see these; any future theory must reproduce the word-length bell and the rigid in-word glyph order below |

## What the manuscript actually looks like, in numbers

- Glyph inventory: 35 types in our tokenizer; the top 24 cover 99.4% of all
  glyphs. The rest are rare marks, mostly from labels and drawings.
- Entropy: H1 3.98 bits/glyph, bigram conditional 2.62, trigram conditional
  2.42. (Raw EVA character level: 2.36, in line with published figures.)
- Words: mean length 4.29 glyphs; distribution is a tight bell peaking at 4
  (25.3%), then 5 (23.2%), 3 (17.7%); longest word in the book is 12 glyphs.
- Vocabulary: 8,065 word types; 69.2% of them occur exactly once; the top 20
  types alone are 19.7% of all tokens. Most common "words": *daiin*, *ol*,
  *chedy*, *aiin*, *shedy*.
- Positional rigidity: the glyph *y* ends 40.3% of all words. *o* starts
  22.9%. The gallows glyphs almost never end a word; *n* essentially never
  starts one (0.01%). Words are built like they have a fixed skeleton:
  prefix class, core, suffix class.
- Adjacent identical words: 0.81% of pairs. Adjacent near-duplicates (one
  glyph different): 4.5%.
- Currier A vs B (the two "languages" / hand groups): A has 11,507 words,
  3,374 types, H2 2.72, mean word length 4.02. B has 23,968 words, 5,019
  types, H2 2.43, mean length 4.39. They share only 1,137 word types. Same
  script and same rules, noticeably different vocabularies and stats. Whatever
  generated this, it ran in (at least) two modes or two hands.

## The controls (why the negative results mean anything)

- Control A: Bede's Latin encrypted with a random substitution. Its statistics
  are identical to plaintext Bede (a substitution is a relabeling; entropy
  cannot change). The solver, given this ciphertext blind, recovered the key
  24/24 and its held-out score (-2.07/char) matched real Latin. So when there
  IS a substitution to find, this pipeline finds it.
- Control B: the manuscript with its word order shuffled. Entropy barely moves
  (H2 2.62 to 2.69) and nothing else changes except word-pair rates. The
  strangeness lives inside the words, not in how words are sequenced.
- First solver attempt (many-to-one assignments, trigram scoring) FAILED its
  control (1/24 keys) and was thrown out; the shipped results use the corrected
  bijective quadgram solver. The failed script is kept in the folder as part
  of the record.

## Method, briefly

- EVA glyph tokenizer: greedy longest-match over the standard multi-letter
  glyphs (cth, ckh, tch, pch, fch, dch, ch, sh, qo), singles otherwise.
- Solver: greedy hill-climbing with basin hopping over bijective
  glyph-to-letter assignments, scored by quadgram conditional log-probability
  trained on Caesar+Bede (Latin) or Dante (Italian). Optimized on characters
  0-9,000, always evaluated on held-out characters 30,000-39,000, so the
  scores quoted cannot be overfitting artifacts.
- Layer tests: the same Bede chunk (166,388 letters, exactly the manuscript's
  glyph count) encrypted five ways, plus a Timm-style generator seeded from
  the manuscript itself; all compared on one metric battery (H1/H2/H3, word
  length distribution, hapax rate, top-word concentration, positional
  concentration, adjacent repeat and near-duplicate rates).
- Caveat: everything inherits the ZL transcription's glyph segmentation. If
  some "glyphs" are really two signs or vice versa, the exact numbers shift;
  published work on other transcriptions lands in the same place (H2 around 2),
  so the conclusions are not riding on that choice.

## Files

- `data/` corpus, transliteration downloads, cleaned reference texts
- `scripts/01_build_corpus.py` corpus build + verification counts
- `scripts/02_baseline_stats.py` step 1 statistics
- `scripts/03_controls_and_solver.py` first solver (failed its control, kept for the record)
- `scripts/03b_solver.py` corrected solver + control runs (the results quoted)
- `scripts/04_layer_tests.py` cipher-on-cipher battery
- `results/baseline_stats.json`, `results/solver_results.json`, `results/layer_tests.json`
