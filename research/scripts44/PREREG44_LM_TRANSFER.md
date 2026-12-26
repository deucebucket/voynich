> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 44 preregistration: small language models on Voynich, predictability and multilingual transfer (issue #154 parts 1 and 3)

Written 2026-11-21, before any round-44 Voynich number was computed. Looked at before writing: corpus sizes and unit inventories of the candidate pool corpora (`data15/corpora/`), training speed of the model on random data, and one Latin Bede fold of the n-gram model and of the transformer (pipeline check). No Voynich, shuffled-Voynich, Timm or noise number has been looked at. Deviations go in a dated "Deviations" section of the report, never silently.

Part 2 of #154 (fake-page check: model-generated pages scored by the battery) is not in this round.

## The project owner's words (verbatim, issue #154)

> [project hypothesis, see Research Questions in the ledger]

## Questions

1. **Predictability.** How predictable is the Voynich glyph stream for small models trained from scratch, against same-size language controls, a word-shuffled Voynich, a Timm-style fake and a structureless noise text? Per-glyph and per-word perplexity, and word-boundary prediction.
2. **Transfer (the project owner's idea).** Does pretraining a small model on language X make it learn Voynich faster (lower held-out Voynich loss after a fixed small Voynich budget) than training from scratch, and does any language help more than the others?

No translation and no meaning comes out of this round. A model's own output on Voynich is not evidence and is not produced. "Closest in structure for this model class" is the strongest label any language can get.

## Data (fixed now)

- **Voynich:** `lib10.load_corpus("voynich_running", version="10b")` (paragraph text), re-tokenized with the **round-1 glyph tokenizer** (`lib10.MULTI`: `cth ckh tch pch fch dch sch ch sh qo`; `cph`/`cfh` are not units). ZL rare codes `@nnn;` and the apostrophe stay single units as in 10b. Its unit count U_v sets the size of every other corpus.
- **Size matching:** every control is the leading words of its text up to U_v units (glyph-level models see equal amounts of glyphs; word counts differ and are reported).
- **Part 1 language controls:** Latin Bede and Italian Dante (`lib10.load_full_text`, letters a-z), and from the 15b pool (`data15/corpora/`): Hebrew (`hebrew_biblical`, vocalised units), Arabic (`arabic_quran`, vocalised), Greek (`greek_nt`), German (`german_luther`), Turkish (`turkish_bible`), Nahuatl (`nahuatl_nt`), Quechua (`quechua_south_bolivian_nt`), Chinese pinyin (`chinese_classical`, pinyin letters plus tone units).
- **Encrypted Latin:** Latin Bede through a seeded monoalphabetic substitution (seed 1).
- **Shuffled Voynich:** `lib10.shuffle_tokens(voynich, "within_page", seed 44)`.
- **Timm-style fake:** `scripts23/sf23/nulls.timm_tokens(voynich, 8)` (round-1 self-citation generator on the Voynich skeleton).
- **Noise (negative control):** Voynich word lengths, units drawn i.i.d. from the Voynich unit frequencies (seed 44).
- **Round-37 simulators:** not on `main` (only the round-37 prereg is), so not used.
- **Part 2 pretraining languages (10, equal size U_v):** latin (`latin_caesar`, a different Latin text from the Bede target), italian (`italian_prose`), hebrew, arabic, greek, german, turkish, nahuatl (`nahuatl_nt`), quechua (`quechua_south_bolivian_nt`), chinese_pinyin, as in Part 1. Families: Italic (latin, italian), Semitic (hebrew, arabic), Hellenic, Germanic, Turkic, Uto-Aztecan, Quechuan, Sinitic.
- **Part 2 targets (7):** voynich; positive controls enc_latin (Bede, enciphered), enc_nahuatl (`nahuatl_guerrero_nt`, enciphered seed 1: a different Nahuatl variety from the nahuatl source), enc_quechua (`quechua_cajamarca_nt`, enciphered: a different Quechua variety from the quechua source); negative controls voynich_shuffled, timm, noise.

## Symbol stream (fixed now)

Units are recoded by their own frequency rank in each corpus: id 0 = word boundary, ids 1..62 = the 62 most frequent units, id 63 = all rarer units. Stream = `w1 _ w2 _ ...` with one boundary after every word; lines and pages are not marked. Because every text is rank-coded, a substitution cipher is invisible to the pipeline: enc_latin is identical to Latin Bede in Part 1 by construction (a pipeline check, not a finding).

## Models (fixed now)

- **n-gram:** interpolated Kneser-Ney, orders 1-6 (2-6 reported, 1 for reference), one absolute discount per order D = n1/(n1+2 n2), uniform base over 64 ids.
- **Transformer (from scratch, CPU):** 4 layers, d=144, 4 heads, feed-forward 576, context 128, learned positions, tied embeddings, dropout 0.1, about 1.03 M parameters. AdamW lr 1e-3, weight decay 0.01, batch 16 x 128, gradient clip 1.0, linear warmup then cosine to 0. One CPU thread per run; up to 8 runs in parallel; CUDA hidden. No LSTM (one neural class only, for budget).

## Part 1: predictability

- **Splits:** 10 contiguous word blocks. Fold f: test = block f, validation = first half of block f+1, train = the rest. 10 folds per corpus.
- **n-gram:** fit on train, score test (bits per symbol for every order; boundary decisions).
- **Transformer:** 1,000 steps, validation every 100 steps, the lowest-validation state is scored on test. Seed = fold.
- **Metrics on test:** H = bits per symbol (all positions, boundaries included); per-glyph perplexity 2^H; bits per word = total bits / number of words; per-word perplexity 2^(bits per word); boundary prediction (predict boundary when P(boundary) > 0.5): accuracy, boundary F1, base rate. Mean, sd and 95% t-interval over the 10 folds.
- **Own-shuffle null (n-gram, 30 seeds):** each corpus shuffled within (pseudo-)pages (Voynich page lengths, cycled, for every corpus) with seeds 1-30; each shuffled copy scored with KN order 5 on all 10 folds. Real value, null mean, null sd, z = (real - null mean)/null sd, ratio real/null mean. Cross-word gain = null mean - real (bits/symbol). Transformer: paired 10-fold difference real vs one shuffle (seed 44 copy; for Voynich this is the voynich_shuffled corpus), 95% CI.

**Controls gate Part 1 (checked before any Voynich number is quoted):**
- C1 pipeline: enc_latin equals Latin Bede at KN-5 to 1e-9 bits.
- C2 positive: Latin Bede and Italian Dante: real KN-5 below own-shuffle null with z <= -3 (cross-word order is detectable).
- C3 negative: noise: KN-6 bits >= KN-1 bits - 0.02 and |z| < 3 against its own shuffle.
- C4 neural adequacy: transformer bits/symbol on Latin Bede <= best KN order + 0.10. If C4 fails, transformer numbers are reported as "undertrained" and Part 1 readouts use KN.

**Readouts (descriptive, with CIs; no meaning):** R1 Voynich bits/symbol and bits/word against each language's interval and rank among languages; R2 cross-word gain z for Voynich (z <= -3 = "word order carries glyph-level predictive information") and its size next to the languages and Timm; R3 boundary F1 for Voynich against languages; R4 Timm and shuffled Voynich against Voynich.

## Part 2: transfer

- **Seeds:** s = 1..10. Seed s fixes the pretraining init and batches, the target split and the re-initialised embeddings.
- **Pretraining:** each source language, 1,000 steps (equal compute for every language), no early stopping. 10 sources x 10 seeds = 100 pretrained models.
- **Target split (seed s):** target cut into 40 contiguous word blocks; a seeded permutation gives 6 blocks fine-tune (15%, the fixed small budget), 2 validation, 10 test. Every source and scratch use the same split within seed s (paired design).
- **Fine-tuning:** 200 steps, lr 1e-3, warmup 20, validation every 25 steps, lowest-validation state scored on test. Scratch = same procedure from a fresh init (seed s).
- **Variant A (frequency-rank mapping):** the pretrained model used as is; target rank r goes into the slot of source rank r (both texts are rank-coded).
- **Variant B (embedding re-init):** symbol embeddings (tied output) for ids 1..63 replaced by fresh random vectors (seed s); boundary row and all other weights kept.
- **Transfer gain:** g_X(s) = test bits/symbol(scratch, s) - test bits/symbol(X, s). Mean, 95% t-interval and percentile bootstrap (10,000) over the 10 seeds; per-family mean gain with CI. Generic gain = mean over the 10 languages.
- **Language advantage:** d_X(s) = g_X(s) - mean over Y != X of g_Y(s); one-sided exact sign-flip test over the 10 seeds (1,024 sign patterns), p_X; Holm over the 10 languages at alpha 0.05 (per target and variant).

**Controls gate Part 2 (per variant):**
- P+ positive: for each of enc_latin (family latin, italian), enc_nahuatl (nahuatl), enc_quechua (quechua): the top-gain language is in the family and at least one family member passes Holm. A variant is **valid** only if all three pass.
- N noise: no language passes Holm on noise.
- Shuffled Voynich and Timm (expected to show little transfer): reported with the same test. Both keep the Voynich within-word glyph statistics, so a glyph-level model may show the same language profile as Voynich; if a language passes Holm on Voynich and also on shuffled or Timm, the label says the affinity is carried by within-word glyph statistics that the shuffle and the Timm generator keep.

**Verdict rule:** language X is labelled "closest in structure for this model class" iff X passes Holm on Voynich in a valid variant ("robust" if in both variants). Otherwise "no language stands out". The project owner's speed question is answered by the generic gain on Voynich (CI excludes 0 or not), next to the generic gain on the controls. Not certified if any gate fails.

## Budget and resumability

All runs append one JSON line per finished job to `results44/*.jsonl` and skip jobs already there; pretrained weights are cached in `results44/cache/` (not committed, rebuildable). Planned wall time about 5 h on CPU. Fewer than the issue's 30 seeds for the neural runs (10) because of the CPU budget; the n-gram nulls use 30.

## Files

`scripts44/lm44.py` (shared code), `440_ngram.py` (Part 1 n-gram and nulls), `441_neural_pred.py` (Part 1 transformer), `442_transfer.py` (Part 2), `443_analyze.py` (gates, tables, verdict), outputs in `results44/`, report `scripts44/REPORT44_LM_TRANSFER.md`.
