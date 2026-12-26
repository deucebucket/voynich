> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 15c (issues #76, #110): Americas corpora through the certified 15b battery

No decipherment claim and no meaning assigned. "Nearest" means a neighbour in a space of eight feature families. Design, criteria and pool are in `results15c/criteria.json`, written before any Americas number.

## Design (unchanged from 15b except the pool)
- Features F1-F7 and F9, F8 off; 10b Voynich truncated to 34,873 tokens; interleaved control split; 30-seed nulls; 80%-without-replacement bootstrap, 60 replicates; CPU, 4 workers.
- Pool: the 35 round-15b full-size languages + the 60 Americas corpora marked usable (all above 34,873 tokens) = 95. No usable Americas corpus lies between 20k and 34,873, so the 20k tier is the 41 old corpora + the 60 + Popol Vuh OCR.
- Reuse: old-corpus vectors, transforms and Voynich replicates come from `results15b/` (read only; deterministic). New jobs: 120 control, 60 full, 61 mid, 107 k5, 184 transform, 55 bootstrap.
- Scale s_k is recomputed over the enlarged pool, so every D and tau differs from 15b. For reference, with the 15b-pool scale tau = 1.090 and Chinese is 1.44.

## Positive control on the enlarged pool: PASS
101 corpora (41 old + 60 Americas), interleaved halves.
| Measure | Value | Bar |
|---|---|---|
| top-1 | 0.970 (98/101) | 0.90 |
| top-3 | 1.000 (101/101) | 0.97 |
| Voynich B nearest own A | rank 1 (D 0.118 vs 1.398 to the next) | rank 1 |
| family-level top-1 | 0.990 (100/101) | not a bar |
| top-1 old 41 / Americas 60 | 0.951 / 0.983 | |
- Misses (all rank 2): Sanskrit (nearest Kabyle, the only family miss), nahuatl_nt (nearest Nahuatl Guerrero NT, same family), Quechua South Bolivian (nearest Quechua Cajamarca, same family). Identification survives ten Quechuas and nine Nahuatls; confusion happens inside a family. Rankings are certified.

## Voynich against the 95 languages (full size)
tau = 1.209 (Bede/Caesar 0.414, Dante/Prose 0.382, Greek NT/Herodotus 1.209). The Greek pair alone sets tau; with the old 15b scale tau is 1.090. Median D between different-family pairs is 1.28; within-family Americas pairs 0.62. **Nothing is at or under tau**, including Chinese. Bootstrap P(D <= tau) is 0.00 for every corpus.

| Rank | Corpus | Family | D | D/tau | Bootstrap rank [5%, 95%] | P(rank 1) |
|---|---|---|---|---|---|---|
| 1 | Classical Chinese | Sinitic | 1.61 | 1.33 | 1 [1, 1] | 0.95 |
| 2 | Nahuatl Huasteca Central, OT (Am) | Uto-Aztecan | 1.68 | 1.39 | 2 [2, 4] | 0.03 |
| 3 | Herodotus | Greek | 1.70 | 1.41 | 4 [2, 4] | 0.00 |
| 4 | Quechua Huallaga, OT (Am) | Quechuan | 1.70 | 1.41 | 3 [2, 4] | 0.02 |
| 5 | Nahuatl, Axolotl mixed (Am) | Uto-Aztecan | 1.74 | 1.44 | 5 [5, 9] | 0.00 |
| 6 | Caesar | Latin | 1.75 | 1.45 | 7 [6, 10] | 0.00 |
| 7 | Quechua South Bolivian, NT (Am) | Quechuan | 1.77 | 1.47 | 7 [5, 9] | 0.00 |
| 9 | Secoya, NT (Am) | Tucanoan | 1.79 | 1.48 | 8 [5, 11] | 0.00 |
| 12 | Nahuatl Huasteca Oriental, NT (Am) | Uto-Aztecan | 1.80 | 1.49 | 10 [6, 16] | 0.00 |
| 13 | Quichua Pastaza N, NT (Am) | Quechuan | 1.80 | 1.49 | 10 [6, 14] | 0.00 |
| 15 | Mapudungun, NT (Am) | Mapudungun | 1.81 | 1.49 | 15 [11, 20] | 0.00 |
| 17 | Shipibo-Konibo, NT (Am) | Panoan | 1.83 | 1.52 | 18 [13, 21] | 0.00 |
| 20 | Bede | Latin | 1.85 | 1.53 | 23 [21, 27] | 0.00 |
| 44 | Nahuatl NT (15b) | Uto-Aztecan | 2.07 | 1.71 | not run | |

- **Chinese holds rank 1** (P = 0.95, above the 0.70 rule) and leads the nearest Americas corpus by 0.07. That gap is small (bootstrap spread of D is about 0.05, and the known spread is too narrow, see 15b), so Chinese vs the nearest Americas varieties is only weakly resolved. Ranks 2-4 (Nahuatl OT, Herodotus, Quechua OT) are interchangeable in the bootstrap.
- **No Americas variety is near.** The best is 1.39 tau. Americas varieties are 10 of the top 17. Ranks 2-17 sit in a band of 0.2 D, so they are not separated.
- **Why Chinese is nearest:** 49% of its squared distance is F9 (type/token ratio, hapax share); the Americas corpora are close on other families. Nahuatl HC OT: F4 positional rigidity 36%, F7 19%, F3 16%, F5 15%, F9 5%. So the Americas varieties are near Voynich on vocabulary type/token and hapax levels (agglutinative languages with heavy inflection have high hapax) and not on word length or positional structure.
- **Leave-one-family-out:** Chinese is rank 1 when F6, F7 or F9 is removed. With F1 removed OCS is first, F2 Herodotus, F3 Ashaninka NT, F4 Nahuatl HC OT, F5 Quechua Huallaga OT. So Chinese's lead depends on the families it matches (F1-F5), and it is not robust to dropping any one of them.
- **20,000 tier (101 corpora):** tau 1.227; Yagua NT 1.61 first, Greek Byzantine 1.64, Chinese 1.66 (rank 3), Quechua OT 1.68. Voynich sample spread 0.074. Nothing under tau; order differs at the top, so rank 1 is size-dependent. The 20k tier is unbootstrapped (as in 15b), so I do not treat its order as a contradiction of the full tier.

## Nearest family
| Family | Best variety | D | Rank of 95 | n | mean D |
|---|---|---|---|---|---|
| Uto-Aztecan (Nahuatl) | Huasteca Central OT | 1.68 | 2 | 9 | 1.92 |
| Quechuan | Huallaga OT | 1.70 | 4 | 12 | 2.00 |
| Tucanoan | Secoya NT | 1.79 | 9 | 3 | 2.14 |
| Mapudungun (Araucanian) | Mapudungun NT | 1.81 | 15 | 1 | 1.81 |
| Panoan | Shipibo-Konibo NT | 1.83 | 17 | 1 | 1.83 |
| Kandoshi | Candoshi NT | 1.84 | 18 | 1 | 1.84 |
| Peba-Yaguan | Yagua NT | 1.87 | 21 | 1 | 1.87 |
| Ticuna (isolate) | Ticuna NT | 1.87 | 24 | 1 | 1.87 |
| Tupi-Guarani | Guarani Wikipedia | 1.92 | 29 | 7 | 2.27 |
| Arawakan | Yanesha NT | 1.94 | 33 | 4 | 2.15 |
| Mayan | Kaqchikel NT | 1.99 | 36 | 9 | 2.30 |
| Jivaroan | Shuar NT | 2.00 | 37 | 5 | 2.17 |
| Barbacoan | Tsafiki NT | 2.08 | 48 | 1 | 2.08 |
| Chiquitano, Boran, Arawan, Tacanan | | 2.21-2.36 | 58-75 | 1 each | |
| Aymaran | Aymara Wikipedia | 3.64 | 95 | 1 | 3.64 |

- Nearest family: Uto-Aztecan (Nahuatl), then Quechuan. Old World comparison best-per-family: Sinitic 1.61, Greek 1.70, Italic 1.75, Germanic 1.79, Semitic 1.81.
- **Mayan** (the project owner's Maya question): best is Kaqchikel NT at 1.99 (1.65 tau, rank 36); K'iche' NT 2.07 (rank 45), Mam 2.28, Chol 2.34. No Mayan variety is near. The colonial Kaqchikel Annals and Chilam Balam are too short (see 15b).
- **Nahuatl:** the nearest is not the old 15b `nahuatl_nt` (rank 44): the Huasteca Central OT and the mixed Axolotl corpus are nearer, and the Nahuatl Bible/Axolotl varieties span rank 2 to 31 (Nahuatl Wikipedia is rank 83). A single Nahuatl text is not representative of the family, so the 15b rank 18 for Nahuatl NT understated the family.
- Aymara has only a Wikipedia corpus (bot stubs and Spanish loans), D 3.64, almost certainly a corpus artefact.

## Bible-text bias
- **The top Americas varieties are OT, not NT.** Nahuatl HC OT, Quechua Huallaga OT, Axolotl rank above their NT siblings (Nahuatl HC NT 1.81, Quechua Huallaga NT 2.01). OT portions have different content (genealogies, laws, narrative), so the "same NT passage" assumption does not hold for the `_ot` rows.
- **Americas Bible corpora cluster with Old World Bible corpora.** Mean pairwise D: Americas Bible - Americas Bible 1.08; Old World Bible - Old World Bible 1.13; Americas Bible - Old World Bible 1.26; Americas Bible - Old World non-Bible 1.56; Old World Bible - Old World non-Bible 1.45. 54 of the 60 Americas corpora (55 Bible-derived plus the 5 non-Bible) are closer to their nearest Old World Bible corpus than to their nearest non-Bible Old World corpus. A genre effect is visible.
- **Repetition features carry it.** Mean F7 lift (rep2): Old World Bible 0.31, Old World non-Bible 0.18, Americas Bible 0.24, Americas non-Bible 0.18; Voynich 0.043. F7 is 28% of squared distance to Voynich for Old World Bible corpora and 22% for Americas Bible, against 11% and 7% for non-Bible. Bible-derived corpora are on average further from Voynich (2.37 Old World, 2.10 Americas) than non-Bible Old World (1.99), while Americas non-Bible (Wikipedia, 2.42) are further still, mostly through F9 (the Wikipedia corpora have high type/token ratio, 0.32 vs Voynich 0.21).
- **Voynich ranking without any Bible-derived corpus:** Chinese 1.50, Herodotus 1.67, Caesar 1.73, Axolotl 1.73 (rank 4; the only Americas corpus in the top 10), Italian prose, Gothic. Removing Bible-derived corpora does not bring any Americas variety nearer.
- **Same language, Bible vs Wikipedia:** Quechua Wikipedia is 1.16 from the nine Quechua Bible varieties, Guarani 1.69, Nahuatl 1.57, against a within-family Americas median of 0.62 and between-family median of 1.28. So genre moves a corpus about as far as a family does; "nearest family" is confounded with "Bible genre" and I cannot separate them with this pool.

## Language+transform pairs
Ranked together with the 35 x 9 pairs of 15b; the 9 transforms were run on the 12 nearest Americas corpora plus the nearest variety of every other Americas family (24 corpora). Pairs not run for the other Americas corpora are untested.
Pairs at or under tau (1.209), 8 pairs:
| Pair | D | D/tau | Bootstrap rank [5%, 95%] |
|---|---|---|---|
| Bede + alphagram | 0.93 | 0.77 | 1 [1, 1] |
| Caesar + alphagram | 1.05 | 0.87 | 2 [2, 3] |
| Chinese + edge markers | 1.09 | 0.90 | 3 [2, 4] |
| Ticuna + edge markers (Am) | 1.09 | 0.90 | 4 [3, 4] |
| Secoya + edge markers (Am) | 1.16 | 0.96 | 5 [5, 6] |
| Tsafiki + edge markers (Am) | 1.17 | 0.96 | 6 [5, 6] |
| Nahuatl HC OT + edge markers (Am) | 1.18 | 0.97 | 7 [7, 8] |
| Shipibo-Konibo + edge markers (Am) | 1.18 | 0.98 | 8 [7, 8] |
Next: Herodotus + alphagram 1.22 (1.01), Nahuatl HC NT + edge 1.26.
- **Edge markers lower D for every language** (mean D over the 24 selected Americas corpora: edge markers 1.45, mark_type 1.94, none 2.00, alphagram 1.99, abbr_susp 2.05, abjad 2.27, abbr_trunc 2.28, naibbe 2.36, verbose 2.93). The five Americas pairs under tau come from the transform, not from the language: with the 15b-scale tau (1.090) only Bede+alpha, Caesar+alpha, Chinese+edge and Ticuna+edge survive. Bede+alphagram stays rank 1 (D 0.93); the caveat is that tau is inflated by the Greek pair and that the bootstrap spread is too narrow (15b), so Bede+alpha vs Caesar+alpha vs Chinese+edge is not resolved after doubling the spread.
- No Americas corpus with a transform beats Bede+alphagram.

## OCR corpora (exploratory, not in the certified pool)
- **Popol Vuh 1861 (33,094 tokens, CER 5.6%, BORDERLINE)**, in the 20k tier: D 1.91 (1.55 tau), rank 37 of 102. Its nearest clean corpora are K'iche' NT 1.00, Achi 1.02, Kaqchikel 1.02 at that scale. It is far from its Mayan relatives (0.88 at the 5k tier against a median clean same-family distance of 0.72), so the OCR/orthography gap is about the size of a within-family difference. Nearest overall is Old English (0.45) and Kabyle at 5k, so the OCR corpus's short word length (mean 3.6) matters more than the language.
- **5,000-token tier** (tau 0.73; Voynich spread 0.17; no control, no bootstrap): Ollanta (Quechua) D 1.50 (2.06 tau), rank 2 of 102, nearest clean Quechua Huaylla Wanca 0.66; Cantares (Nahuatl) D 1.62 (2.23 tau), rank 11, nearest clean Axolotl 0.50. Nothing is under tau. At this size Yagua, Secoya, Quechua South Bolivian and Greek Byzantine lead; the 5k ranking is not comparable with the full tier, and Voynich's own spread (0.17) is large relative to the gaps. The two short OCR texts sit near the top only because they are small samples.

## Summary against Chinese and Latin
- Chinese is first at D 1.61 (1.33 tau), then Nahuatl HC OT 1.68, Herodotus 1.70, Quechua OT 1.70, Axolotl 1.74, Caesar 1.75; Bede 1.85 (rank 20). Americas varieties sit among the Old World languages, not apart from them.
- Latin and Chinese remain nearest by single items. Only Chinese is resolved; the Americas varieties sit 0.07-0.2 further.

## Caveats
- Americas corpora are mostly modern Bible translations (NT and OT) on an orthography chosen by the translators (here a Latin-with-glottal-mark scheme), later texts than any period source.
- Tau is set by one pair (Greek NT/Herodotus, 1.21) and is roughly 3x the Latin and Italian pairs; "under tau" at 1.21 is generous.
- Bootstrap: 65 items (35 old + 30 nearest Americas); the rest are far (rank > 40) and not bootstrapped. Spread is too narrow (15b).
- The control shows identification within the pool, not that a true neighbour would be found if absent.
- Agglutinative Americas languages share high hapax and TTR with Voynich on F9, but are far on repetition (Voynich rep2 lift 0.043 vs 0.18-0.31 in corpora here).
- Transforms are single seeded instances.

## Files
- Scripts (`scripts15c/`): `w15c.py` (glue importing `scripts15b/w15b.py`), `150c_criteria.py`, `152c_battery.py`, `153c_rank.py`, `154c_bootstrap.py`, `155c_summarize.py`.
- Results (`results15c/`): `criteria.json`, `battery_{even,full,mid,k5,trans}.jsonl`, `ranking.json`, `boot_full.jsonl`, `boot_jobs.json`, `trans_jobs.json`, `summary.json`, `tables.md`, logs, `run_chain.sh`.
- Not touched: `scripts15/`, `scripts15b/`, `results15/`, `results15b/`, README, CHANGELOG.
