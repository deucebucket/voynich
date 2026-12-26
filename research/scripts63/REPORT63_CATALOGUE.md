> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 63 report: is the text laid out like a catalogue, price list or list of services? (issues #188, #112, #170)

Preregistration: `scripts63/PREREG63_CATALOGUE.md` (PR #264), merged before anything was computed. Corpus 10b (`voynich_running`). Code: `scripts63/630_build_controls.py`, `lib63.py`, `631_run.py`. Results: `results63/genre63.json`, `results63/column63.json`. Sources: `data63/SOURCES.md`.

## Verdict

**Not supported.** By the preregistered rule, no section of the Voynich text has the line layout of a catalogue, tariff, price list, inventory or account.

- **The positive control works.** Trained on 18 real documents and tested with each document held out, the classifier separates list documents from recipes, herbals and prose with a block-level balanced accuracy of **0.906**. The gate needed 0.80. Five of the six list documents are placed as lists. The sale catalogue, which has no prices, is the one that is not (P(list) 0.41). A simulated catalogue written in Voynich words on the Voynich line skeleton is placed as a list in 100% of its blocks, and so is the weak version with a value column on only half its lines. The Timm fake (P(list) 0.001) and encrypted Bede (0.03) are not lists.
- **Every Voynich section sits on the non-list side.** Mean P(list) over 1,000 random 100-line stretches: herbal A 0.09, herbal B 0.04, biological 0.12, stars 0.01, pharmaceutical 0.09, text_only 0.005, whole text 0.05. Herbal A, herbal B, stars, pharmaceutical, text_only and the whole text are **not catalogue-like** (90% interval entirely below 0.5). Biological is **undetermined**: its mean is 0.12, but some 100-line stretches reach 0.72. Cosmological + astronomical (163 lines, descriptive) is also undetermined. Not one cell meets the catalogue-like rule. The 4-class model puts every main cell nearest **prose** (pharmaceutical has its highest class probability for recipe, 0.46, but its nearest centroid is prose).
- **The line structure does push herbal A, herbal B, biological and the whole text toward lists, compared with their own shuffled text** (z +11 to +14 against the within-page shuffle). Stars and text_only are not pushed (z +0.7, -0.4). This is the closed-line effect of rounds 47, 51 and 53. It moves the text from about 0.01 to about 0.05-0.12, a long way short of the list documents (0.65-1.00).
- **Line-final m/g is a line-end class but not a value column.** It is as concentrated at the line end as a price list's value column is: 9-25% of lines end in m/g (list range 6-39%), and 56-94% of m/g tokens are line-final, against 10-16% in the shuffled text (z +10 to +69). But it is an **open class**: 333 different m/g words are needed to cover 80% of m/g-ending lines in the whole text, and each word repeats only 1.2-2.2 times. A price list's column is 1-15 types, each repeated 10-242 times ("d" ends 242 of the 1673 Rome price lines). By the preregistered rule m/g is **"partly"** like a value column in every section: coverage and exclusivity fall inside the list range and closure falls outside. The rule turns out to be weak, though. Five of the 8 recipe and herbal documents also get "partly". **The part that is specific to price lists, a small set of repeated unit signs, is the part m/g lacks.**

No meaning is given to any word or glyph. No value is assigned to any sign.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Sources (control documents)

| Id | Class | Document | Source | Lines used | Blocks |
|---|---|---|---|---|---|
| tariff_1550 | list | *The rates of the custome house*, London 1550 (customs tariff) | EEBO-TCP A21347 | 315 | 3 |
| rome_rates_1673 | list | *The Book of rates now used in the sin custom-house of the church of Rome*, 1673 (prices of dispensations: services offered) | EEBO-TCP A38175 | 1,147 | 11 |
| music_catalogue_1691 | list | *A Catalogue of ancient and modern musick books*, 1691 (sale catalogue, no prices) | EEBO-TCP A31255 | 802 | 8 |
| tcp_tables | list | Officers' fees, port of London 1615; bell-men and grave-makers' prices, Edinburgh 1658; tonnage and poundage account 1642 | EEBO-TCP A22113, B03010, A24509 | 353 | 3 |
| richmond_inventories | list | Raine, *Wills and Inventories ... Archdeaconry of Richmond*, Surtees 26, 1853 (15th-16th c. inventories) | archive.org OCR | 1,500 | 15 |
| durham_accounts | list | Raine, *Durham Household Book* 1530-34, Surtees 18, 1844 (bursar's accounts) | archive.org OCR | 1,500 | 15 |
| forme_of_cury | recipe | *The Forme of Cury*, c. 1390 (Pegge 1780) | Project Gutenberg #8102 | 1,500 | 15 |
| good_huswife_1587 | recipe | Dawson, *The good huswifes jewell*, 1587 | EEBO-TCP A19957 | 1,500 | 15 |
| widowes_treasure_1588 | recipe | *The widowes treasure*, 1588 | EEBO-TCP A09123 | 1,500 | 15 |
| gentlewoman_1653 | recipe | *A true gentlewomans delight*, 1653 | EEBO-TCP A47270 | 1,500 | 15 |
| celsus_5_6 | recipe | Celsus, *De medicina* 5-6 | data38 (LacusCurtius) | 1,500 | 15 |
| herball_1552 | herbal | *A boke of the propreties of herbes called an herball*, 1552 | EEBO-TCP A03040 | 1,500 | 15 |
| gerard_1633 | herbal | Gerard/Johnson, *The herball*, 1633 | EEBO-TCP A01622 | 1,500 | 15 |
| compleat_herbal_1694 | herbal | Pechey, *The compleat herbal*, 1694 | EEBO-TCP A53912 | 1,500 | 15 |
| bede, caesar, italian_prose, dante | prose | round-10 controls, natural paragraphs (Dante: verses) | data10 | 1,500 each | 15 each |

Searched and not usable: the German apothecary *Taxa* on archive.org (Basel 1701, 1731), because the Fraktur OCR scrambles the item and price columns; Bristol particulars of account (Carus-Wilson 1937), which are not public domain. No public-domain bathhouse or bath-service tariff was found. The Rome price list and the bell-men fee table are the "services offered" documents. URLs and licences are in `data63/SOURCES.md`.

Each document's units (entries, recipes, paragraphs, verses, headings) are written into lines with capacities drawn from the Voynich words-per-line distribution. A new unit starts a new line. A short entry is one line and a long paragraph wraps.

## Controls

| Control | Role | Result | As expected? |
|---|---|---|---|
| Leave-one-document-out classifier (G1) | positive | binary balanced accuracy 0.906; list docs failing: 1 (music catalogue 0.41) | yes, gate passed |
| Simulated catalogue on the Voynich skeleton (G2) | positive | P(list) 1.000, 100% of 41 blocks | yes, gate passed |
| Simulated catalogue, value column on 50% of lines | sensitivity | P(list) 1.000 | detects a half-filled column |
| Timm fake (seed 63) | negative | 0.001 (argmax prose) | yes, not list |
| Encrypted Bede (seed 1) | negative | 0.028 | yes |
| Bede, Caesar, Italian prose, Dante (held out) | negative | 0.024, 0.018, 0.017, 0.172 | yes |
| Shuffled Voynich (within page, 30 seeds) | null | 0.005-0.057 per cell | the baseline for z |
| Litanies (data20, not trained) | out-of-sample list without values | 0.870 (93% of blocks) | the classifier detects list layout in general, not prices only |
| Psalms (data20) | out-of-sample verse | 0.239 | not list |

Leave-one-out 4-class confusion (rows true, columns predicted; blocks). The 4-class model (secondary) separates list well but mixes recipe, herbal and prose (balanced accuracy 0.54):

| | list | recipe | herbal | prose |
|---|---|---|---|---|
| list | 45 | 3 | 7 | 0 |
| recipe | 1 | 34 | 21 | 19 |
| herbal | 3 | 14 | 16 | 12 |
| prose | 1 | 12 | 16 | 31 |

Weights of the final binary model toward "list" (standardised): F3 end-exclusive types +3.35, F6 same final word on adjacent lines +1.58, F4 start-exclusive +1.06, F11 short lines +1.04, F5 final-unit concentration +0.81, F2 start top-5 -0.80, F1 end top-5 +0.75, F9 adjacent-line overlap -0.70.

Held-out P(list) per control document: tariff 1.000, Rome rates 0.995, Durham accounts 0.916, Richmond inventories 0.896, TCP tables 0.654, music catalogue 0.409; herbals 0.02-0.29; recipes 0.01-0.23; prose 0.02-0.17.

## Voynich placement per section

P(list): mean over non-overlapping 100-line blocks; pseudo = 1,000 random 100-line stretches (mean and 90% interval); null = within-page shuffled Voynich (30 seeds).

| Cell | Lines | Blocks | P(list) | Pseudo mean [90%] | Null mean ± sd | z | 4-class mean (list / recipe / herbal / prose) | Nearest centroid | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| herbal A | 1,225 | 12 | 0.093 | 0.094 [0.001, 0.462] | 0.013 ± 0.007 | +11.3 | .04 / .21 / .11 / **.64** | prose | not catalogue-like |
| herbal B | 377 | 3 | 0.045 | 0.036 [0.001, 0.122] | 0.005 ± 0.003 | +13.6 | .01 / .35 / .04 / **.61** | recipe | not catalogue-like |
| biological | 745 | 7 | 0.094 | 0.121 [0.001, 0.721] | 0.010 ± 0.006 | +13.1 | .06 / .21 / .08 / **.65** | prose | undetermined |
| stars | 1,164 | 11 | 0.011 | 0.010 [0.000, 0.039] | 0.007 ± 0.007 | +0.7 | .00 / .10 / .01 / **.89** | prose | not catalogue-like |
| pharmaceutical | 224 | 2 | 0.040 | 0.085 [0.001, 0.439] | 0.014 ± 0.014 | +1.8 | .02 / **.46** / .19 / .33 | prose | not catalogue-like |
| text_only | 226 | 2 | 0.003 | 0.005 [0.001, 0.015] | 0.005 ± 0.005 | -0.4 | .00 / .08 / .01 / **.92** | prose | not catalogue-like |
| cosmo + astro (descr.) | 163 | 1 | 0.200 | 0.357 [0.045, 0.686] | 0.057 ± 0.054 | +2.6 | .09 / .42 / **.48** / .01 | herbal | undetermined |
| whole text | 4,130 | 41 | 0.057 | 0.053 [0.001, 0.287] | 0.010 ± 0.003 | +14.0 | .02 / .25 / .10 / **.63** | prose | not catalogue-like |

Catalogue-like cells: 0 of 6, so the overall verdict is **not supported**.

The **biological** section, which round 36 found the most list-like, is again the closest of the main cells. Its highest stretch reaches P(list) 0.72, but its mean is 0.12 and the 4-class model still prefers prose. What separates the Voynich sections from the list documents is mainly F3 (end-exclusive types; Voynich +0.01 to +0.08, tariff and price lists far higher), F6 (the same final word on adjacent lines, about 0 in Voynich) and F9 (adjacent lines share vocabulary: +0.26 to +0.50, as in prose and recipes, whereas list entries are independent).

## Line-final m/g compared with a price list's value column

C1 coverage = share of lines ending in the class; C2 closure = types needed for 80% of class-ending lines / class-ending lines (small = closed); C3 exclusivity = share of the class's tokens that are line-final; C4 = class-ending tokens per type; C5 = penultimate-word concentration on class-ending lines minus other lines.

| Document / cell | C1 | C2 | C3 | C4 | C5 | Column types (top) | Rule call |
|---|---|---|---|---|---|---|---|
| tariff_1550 | 0.392 | 0.009 | 0.974 | 56.0 | 0.345 | d 107, l 5 | value-column-like |
| rome_rates_1673 | 0.220 | 0.004 | 0.996 | 242.0 | 0.662 | d 242 | value-column-like |
| richmond_inventories | 0.230 | 0.006 | 0.883 | 39.8 | 0.400 | d 246, is, xxs, xs, xls | value-column-like |
| durham_accounts | 0.121 | 0.052 | 0.642 | 10.3 | 0.063 | 6d, sd, 3d, lod, d | value-column-like |
| music_catalogue_1691 | 0.141 | 0.038 | 0.876 | 15.1 | 0.506 | 4to, fol, folio | value-column-like |
| tcp_tables | 0.062 | 0.048 | 0.750 | 10.5 | 0.686 | 0, 08 | value-column-like |
| **list range** | 0.06-0.39 | 0.004-0.052 | 0.64-1.00 | 10-242 | 0.06-0.69 | | |
| recipes (5) | 0.004-0.131 | 0.05-0.33 | 0.60-0.90 | 3-13 | 0.52-0.82 | | 3 partly, 2 not |
| herbals (3) | 0.002-0.053 | 0.03-0.33 | 0.60-0.82 | 3-15 | 0.58-0.71 | | 2 partly, 1 not |
| prose (4) | 0.002-0.007 | 0.33 | 0.60 | 3 | 0.76-0.88 | | 4 not |
| **Voynich m/g, herbal A** | 0.130 | 0.478 | 0.568 | 1.5 | 0.073 | 107 types | partly (C1, C5) |
| herbal B | 0.247 | 0.398 | 0.715 | 1.7 | 0.056 | 55 | partly (C1, C3) |
| biological | 0.085 | 0.484 | 0.939 | 1.5 | 0.137 | 42 | partly (C1, C3, C5) |
| stars | 0.250 | 0.340 | 0.778 | 1.9 | 0.084 | 157 | partly (C1, C3, C5) |
| pharmaceutical | 0.161 | 0.639 | 0.562 | 1.2 | 0.207 | 30 | partly (C1, C5) |
| text_only | 0.196 | 0.568 | 0.772 | 1.3 | 0.129 | 33 | partly (C1, C3, C5) |
| whole text | 0.176 | 0.261 | 0.708 | 2.2 | 0.029 | 333 | partly (C1, C3) |
| simulated catalogue (m/g units) | 1.000 | 0.001 | 0.744 | 1,026 | n/a | 4 | not (C1 above range) |

Shuffled-Voynich null for m/g (30 seeds): C1 0.010-0.051 and C3 0.095-0.161. The observed values are 3.5x to 8.5x higher, z +10 (pharmaceutical) to +69 (whole text). The m/g end preference is real and strong.

With the list documents' own definition of a column (types with at least 5 occurrences, at least 60% line-final), the Voynich column is am, dam, oly, otam, qokam, okam... (whole text: 52 types, C2 0.053, C4 10.2). That is at the open edge of the Durham accounts, the loosest list document, and far from the tariffs. Section by section it is 1-17 types with C2 0.08-0.33, outside the list range.

Numerals (list documents only, descriptive): the 10 commonest numeral values cover 41-85% of numerals (tariff 85%: 6, 8, 20, 3, 10, 13 s./d. amounts). Numerals are on the second-to-last word in 9-49% of lines and on the last word in only 10-22%. The last word is usually the unit sign. The Voynich text has no numeral notation, so this cannot be compared.

## Reading

- What a price list has and Voynich has: closed lines, and a class of forms that prefers the line end. Rounds 47, 51 and 53 already found this.
- What a price list has and Voynich lacks: a small, heavily repeated set of end signs ("d", "s", "li"); the same end word on consecutive lines; entries whose vocabulary does not run on into the next line; a closed class of numerals just before the end sign (C5 is 0.03-0.21 for m/g, against 0.35-0.69 for the tariffs and inventories).
- The project owner's [project hypothesis, see Research Questions in the ledger] sign is the subject of round 62 (d/f/p in quantity slots). Nothing here tests a particular glyph as a unit.

## Deviations

- **D1 (build, before any feature was computed):** the Richmond inventories are printed run-on. Besides the preregistered cuts at Item/Inprimis/Imprimis/Summa, each inventory span is also cut after a money value (numeral + li/s/d/ob, or a fused form like "xxs") that is followed by a non-value word. This restores the one-item-per-line layout of the manuscripts. OCR list units longer than 80 tokens (will prose, notes, index text) are dropped from the Richmond and Durham documents. The cut helps the list class reach its own value column and has no effect on the Voynich side.
- None in the run: the gates, thresholds, seeds and verdict rule are as preregistered.

## Limits

- The list class is early modern English (and English/Latin OCR) and the Voynich text is not. The signatures are positional and type-based, so they do not need the language, but morphology (inflection, abbreviation habits) still affects type counts.
- The classifier detects list layout in general. The litanies, which have no values, are placed as lists. A Voynich "list" placement would therefore not have singled out prices. None was found.
- Wrapping list entries at Voynich line capacities splits some entries (the 1550 tariff's 237 entries become 315 lines). That makes the controls slightly less list-like, a conservative choice for the positive control, which still passed.
- The m/g rule (C1, C2, C3, C5 inside the list range) proved weak. Recipes and herbals also reach "partly". Closure (C2/C4) is the discriminating part, and it is also size-dependent: a larger text has more types.
- Small cells (pharmaceutical and text_only, 2 blocks each; cosmo/astro 1 block) have wide intervals.
- OCR noise in the two Surtees volumes ("lod" for "10d", "sd" for "8d") splits value types and so makes those documents look less closed. They still classify as lists.
- No medieval apothecary *Taxa* or bathhouse tariff could be used. The closest are the 1550 customs tariff (goods), the 1673 Rome rates and the 1658 fee table (services).
