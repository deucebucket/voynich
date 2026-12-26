# Hauer & Kondrak: Hebrew with anagrammed words

**Year:** 2016 (journal), widely reported in 2018
**Status:** contested; the language identification is a weak lead, the "decipherment" is not accepted

## Citation
B. Hauer and G. Kondrak, "Decoding Anagrammed Texts Written in an Unknown Language and Script", *Transactions of the Association for Computational Linguistics* 4, 2016, 75-86. https://doi.org/10.1162/tacl_a_00084 (local: `ledger/sources/hauer_kondrak_2016/paper.pdf`)

## Exact claim
1. Three algorithms identify the language behind a substitution cipher; the best is 97% accurate on 380 languages (Universal Declaration of Human Rights texts).
2. Applied to the manuscript, the methods rank Hebrew first.
3. If the manuscript is a substitution cipher of unvowelled Hebrew with letters reordered inside each word, the first line decodes, after spelling corrections, into words that Google Translate renders as "She made recommendations to the priest, man of the house and me and people". The authors call this "not quite a coherent sentence".

## Method
Language identification by character frequency, pattern decomposition and trial decipherment. Then a joint substitution-plus-anagram solver with a Hebrew word list, scored by the share of decoded words found in the dictionary.

## Data and transcription
The Currier-alphabet transcription obtained from Reddy & Knight; 43 pages for identification, the first 10 pages (3,726 words) for decoding. Target texts: UDHR in 380 modern languages; a Hebrew corpus (Tanach) for the decoder.

## Controls run
- Positive controls: yes, strong. Known texts in five languages were enciphered and anagrammed, then decoded (word accuracy reported).
- In-vocabulary rate compared across candidate languages: yes.
- A null for the manuscript result (shuffled Voynich, a generator text or gibberish through the same solver): **no**.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | no | Enciphered and anagrammed known texts were decoded |
| 2 | No own-shuffle baseline | yes | No measure of how many "Hebrew dictionary hits" a glyph-shuffled Voynich or random text earns under free anagramming |
| 3 | Single run, no variance | unclear | Solver restarts are averaged for controls; the Voynich result is one outcome |
| 4 | Mismatched controls | yes | 1948 legal prose in modern languages (modern Hebrew included) as the reference for a 15th-century herbal; UDHR samples are about 1,700 words |
| 5 | Train/test leakage | no | Models trained on separate text |
| 6 | Saturating / ill-posed metric | yes | Anagramming plus a vowel-less dictionary makes most short strings match some word; the ceiling is close |
| 7 | Narrow operationalization | no | The paper is explicit that it tests one cipher family |
| 8 | Transcription dependence | yes | One transcription, Currier alphabet, spaces trusted |
| 9 | Overclaiming | unclear | The paper hedges; the press coverage ("AI deciphers Voynich") did not |
| 10 | Multiple comparisons | yes | 380 languages ranked; Hebrew and Esperanto come out on top of one list, Malay and Arabic on another; one is followed up |

## Later work
- Hebraists and manuscript scholars rejected the sample sentence (ungrammatical, needs Google Translate's tolerance and hand corrections).
- Bowern & Lindemann (2021) found Hebrew and other abjads do not match Voynich character entropy, and Lindemann (2022) ranks Semitic languages "possible but less likely" on word statistics.
- Nobody has extended the decoding beyond the first lines.

## Retestable?
Partly. The solver is not in this repo, but the missing null needs only a Hebrew word list (public) and the anagram rule: for each Voynich word under the best substitution, is its sorted-letter form in the dictionary? Compare with `glyph_within_word` shuffles (anagramming is invariant to these, which is itself the problem), with the Timm & Schinner text and with the Naibbe ciphertext of Latin, both in `ledger/sources/`. If meaningless text gets the same hit rate, the result carries no information.

## Retest priority
**Medium.** One afternoon with a public word list would settle whether the Hebrew hit rate means anything.

## Source check
Paper downloaded today; sentence, page counts and control design checked against the local text.
