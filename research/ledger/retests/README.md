# Ledger retests

Three retests of published claims, chosen as the highest-priority ones that could be run with repo data plus published data already in `ledger/sources/`. Each has a positive control, own-shuffle nulls with 30 seeds, and writes a JSON file next to its script. All statistics and shuffles come from `scripts10/lib10.py` on the corrected `data10/` corpora. `data/caesar.txt` is not used.

Run from anywhere (about 2 to 3 minutes each on 16 cores):

```
python3 ledger/retests/wordlen-autocorrelation/retest_wordlen_autocorr.py
python3 ledger/retests/self-citation-local-similarity/retest_local_similarity.py
python3 ledger/retests/keyword-section-information/retest_mz_information.py
```

| Folder | Claim retested | Claim file | Result file |
|---|---|---|---|
| `wordlen-autocorrelation/` | Gaskell & Bowern 2022: positive word-length autocorrelation, shared with gibberish. Also round 4's "word-length rhythm". | `claims/gaskell-bowern-gibberish.md` | `results_wordlen_autocorr.json` |
| `self-citation-local-similarity/` | Timm & Schinner 2020: near-copies of a word cluster just before it. | `claims/timm-schinner-self-citation.md` | `results_local_similarity.json` |
| `keyword-section-information/` | Montemurro & Zanette 2013: section information shows linguistic structure. | `claims/montemurro-zanette-keywords.md` | `results_mz_information.json` |
| `common/` | Loaders for the published external corpora, the same-line-position null, the seed runner. | | |

## Corpora used

- From `data10/`: `voynich_running`, the same with uncertain spaces merged, `latin_bede`, `latin_caesar`, `italian_dante`, `italian_prose` (on the Voynich line and page skeleton unless stated).
- From `ledger/sources/`: Timm & Schinner's published generator output (10,832 tokens); Greshko's Naibbe ciphertext of Pliny (34,764 tokens); two more Voynich transliterations, v101 and Takahashi EVA, as shipped with Gaskell & Bowern's data; their 38 human gibberish samples.

## Results in brief

**1. Word-length autocorrelation, lag 1** (real value; mean of within-page shuffles; z)

| Text | Real | Shuffle | z |
|---|---|---|---|
| Voynich, ZL running text | +0.120 | +0.043 | +18.9 |
| Voynich, uncertain spaces merged | +0.107 | +0.044 | +12.3 |
| Voynich, v101 | +0.209 | +0.063 | +36.1 |
| Voynich, Takahashi | +0.100 | +0.042 | +9.9 |
| Latin, Bede / Caesar | +0.007 / -0.001 | +0.012 / 0.000 | -1.0 / -0.3 |
| Italian, Dante / Decameron | -0.154 / -0.156 | -0.003 / +0.004 | -24.8 / -32.9 |
| Timm & Schinner generator | -0.001 | +0.020 | -2.0 |
| Naibbe ciphertext | -0.024 | +0.001 | -4.1 |
| 37 gibberish samples | median -0.008 | | 19% above z=2, 14% below z=-2 |

- Against the within-line shuffle Voynich is still at z = +13.3, and against the same-line-position shuffle at z = +14.6. So it is word-to-word dependence, not page mix and not the line-position profile.
- Lags 2 and 3 are different. Against the within-line shuffle they are at z = +0.6 and z = -2.1. Round 4's "+0.080 and +0.069 at lags 2 and 3" are line and page composition, not rhythm.
- Positive control: an AR(1) dependence planted in shuffled text is recovered in proportion (phi 0.05 gives r = 0.048, z = +10; phi 0 gives z = 0.0).

**2. Near-copies before a word** (share of adjacent pairs one glyph apart; within-page shuffle; z)

| Text | Real | Shuffle | z |
|---|---|---|---|
| Voynich, ZL running text | 4.34% | 3.43% | +9.9 |
| Voynich, v101 / Takahashi / merged | 4.71% / 4.53% / 3.73% | 4.05% / 3.79% / 2.89% | +8.2 / +8.3 / +8.4 |
| Timm & Schinner generator | 6.57% | 4.78% | +10.2 |
| Latin, Bede / Caesar | 0.20% / 0.21% | 0.44% / 0.41% | -7.4 / -6.4 |
| Italian, Dante / Decameron | 2.00% / 0.91% | 3.54% / 2.02% | -20.9 / -16.3 |
| Naibbe ciphertext | 1.46% | 1.85% | -5.3 |

- With a 20-word window: Voynich 41.3% real, 39.1% within-page shuffle, 31.0% global shuffle. Four fifths of the effect is shared page vocabulary; one fifth is locality inside the page.
- In the manuscript the excess decays smoothly over about 12 words. In the generator text it sits at distance 1 and at distances 10 to 12 only.
- Positive control: copy-and-mutate planted in shuffled Latin at rate 1% is detected at z = +7; rate 0 gives z = -0.7.

**3. Section information, bits per word above the global shuffle** (all texts cut to 10,832 tokens)

| Text | Excess |
|---|---|
| Voynich / Currier A only / Currier B only | 0.168 / 0.169 / 0.202 |
| Latin, Bede / Caesar | 0.184 / 0.128 |
| Italian, Decameron / Dante | 0.139 / 0.065 |
| Timm & Schinner generator (meaningless) | 0.456 |
| Recency-copy text, 10% copies (meaningless) | 0.111 |
| IID words | 0.003 |
| Naibbe ciphertext of Pliny (meaningful) | 0.003 |

- The measurement replicates and holds inside each Currier language.
- The inference does not: meaningless texts with drifting vocabulary score as high as languages, and a meaningful text under a letter-level cipher scores zero.

## Limits

- One published sample each of the generator text and the Naibbe ciphertext; neither was regenerated with other seeds.
- The generator text is a third of the manuscript's length. Retest 3 cuts every text to that length; retests 1 and 2 compare each text with its own shuffles, so z values are not comparable across texts of different length.
- The gibberish samples are 100 to 480 words. Their individual z values have little power.
- v101 and Takahashi files have no page marks; blank-line blocks stand in for pages.
- Language controls sit on the Voynich line skeleton, so their within-line results say nothing about real line structure.
