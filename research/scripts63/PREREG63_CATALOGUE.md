> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 63 preregistration: is the text laid out like a catalogue, price list or list of services? (issues #188, #112, #170)

Written and merged before any genre feature, classifier or line-final statistic was computed on any text. What was done before writing: the control sources below were located and fetched, and their markup or OCR layout was looked at (a few hundred characters each) to decide how entries can be cut. Nothing was computed on the Voynich text except the words-per-line distribution of `voynich_running` 10b (mean 8.5, median 9), which is the line-capacity distribution used below. No meaning is assigned to any word or glyph and no value is given to any sign.

Round 62 (`scripts62/`, running) tests d/f/p as unit signs inside recipe-quantity slots. This round does not touch that question. It asks only about the whole-document genre.

## Owner's words (verbatim)

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

## Hypothesis

H: the text (or some sections of it) has the layout of a catalogue, price list, tariff or list of goods or services offered (an apothecary shop, a bathhouse or similar), with values written as unit signs at a fixed place in the line.

Prior rounds that bear on it: round 36 (no register rows in any section; biological the most list-like unit), round 34 (time/value log not supported), rounds 47, 51 and 53 (lines are closed units; line-final m/g is a fixed end marker; line-start prefix plus a common stem; consecutive lines avoid the same first glyph), round 40 (label reuse at null). A catalogue predicts what these rounds found about closed lines; this round asks whether the full set of line signatures matches real price lists better than it matches recipes, herbals and prose.

## 1. Control documents (real, public domain, with entries)

| Id | Genre class | Document | Source | Entry (unit) |
|---|---|---|---|---|
| `tariff_1550` | list | *The rates of the custome house bothe inwarde and outwarde*, London 1550 (customs tariff: item, measure, rate in s. and d.) | EEBO-TCP A21347 (public domain, CC0 transcription), GitHub `textcreationpartnership/A21347` | TEI `<item>` |
| `rome_rates_1673` | list | *The Book of rates now used in the sin custom-house of the church of Rome*, London 1673 (price list of dispensations, pardons, services: entry, then l. s. d.) | EEBO-TCP A38175 | `<item>` |
| `music_catalogue_1691` | list | *A Catalogue of ancient and modern musick books*, London 1691 (sale catalogue of goods offered, numbered entries) | EEBO-TCP A31255 | `<item>`, `<row>` (cells joined) |
| `tcp_tables` | list | three short fee/price tables pooled as one document: *Officers fees ... port of London* 1615 (A22113), *The table of the prices to be payed to the bell-men and grave-makers*, Edinburgh 1658 (B03010), *An account of monies disbursed out of the tonnage and poundage* 1642 (A24509) | EEBO-TCP | `<row>` (cells joined), `<item>` |
| `richmond_inventories` | list | Raine (ed.), *Wills and Inventories from the Registry of the Archdeaconry of Richmond*, Surtees Society 26, 1853 (15th-16th c. probate inventories, "Item ... price xij d.") | archive.org `willsandinvento01raingoog` (OCR text) | text from each "Inprimis/Imprimis" to the next "Summa", cut at Item / Inprimis / Imprimis / Summa |
| `durham_accounts` | list | Raine (ed.), *The Durham Household Book: accounts of the bursar of the monastery of Durham 1530-1534*, Surtees Society 18, 1844 (account entries "Et in ... 4s. 2d.") | archive.org `durhamhouseholdb18surtuoft` (OCR) | text from the first "Et in", cut before every "Et " + lower-case word and before upper-case headings ending in a dash; running page heads (lines with no lower-case letter) removed |
| `forme_of_cury` | recipe | *The Forme of Cury*, c. 1390, ed. Pegge 1780 | Project Gutenberg #8102 via archive.org `theformeofcury08102gut` | one recipe (heading line + text); bracketed note markers and footnote blocks removed |
| `good_huswife_1587` | recipe | Dawson, *The good huswifes jewell*, 1587 | EEBO-TCP A19957 | `<p>`, `<head>` |
| `widowes_treasure_1588` | recipe | *The widowes treasure*, 1588 (medical and household receipts) | EEBO-TCP A09123 | `<p>`, `<head>` |
| `gentlewoman_1653` | recipe | *A true gentlewomans delight*, 1653 | EEBO-TCP A47270 | `<p>`, `<head>` |
| `celsus_5_6` | recipe | Celsus, *De medicina* books 5-6 (compound medicines), Marx 1915 via LacusCurtius | local `data38/celsus_tokens.json` (round 38) | one chapter |
| `herball_1552` | herbal | *A boke of the propreties of herbes called an herball*, 1552 | EEBO-TCP A03040 | `<p>`, `<head>` |
| `gerard_1633` | herbal | Gerard/Johnson, *The herball or Generall historie of plantes*, 1633 (first 1,500 lines of the body) | EEBO-TCP A01622 | `<p>`, `<head>` |
| `compleat_herbal_1694` | herbal | Pechey, *The compleat herbal of physical plants*, 1694 | EEBO-TCP A53912 | `<p>`, `<head>` |
| `bede` | prose | Bede, *Historia ecclesiastica* (Latin) | `data10` `latin_bede`, natural segmentation | natural paragraph |
| `caesar` | prose | Caesar, *De bello Gallico* (Latin) | `data10` `latin_caesar` | natural paragraph |
| `italian_prose` | prose | Italian prose (round 10 control) | `data10` `italian_prose` | natural paragraph |
| `dante` | prose (verse) | Dante, *Commedia* | `data10` `italian_dante` | one verse |

Front and back matter of the TCP files (`<front>`, `<back>`), `<note>`, `<desc>`, `<gap>`, `<figure>` are dropped; TCP `<head>` is its own unit. Searched and not usable: the 16th-18th c. German apothecary *Taxa* on archive.org (Basel 1701 `b30524775`, 1731 `b30545456`): the Fraktur OCR scrambles the item/price columns, so no entry can be recovered; tested on one page and excluded. Bristol particulars of account (Carus-Wilson, Bristol Record Society 7, 1937) are not public domain and were not used. No bathhouse or bath-service tariff with a public-domain transcription was found; the Rome service price list and the bell-men/grave-makers fee table are the "services offered" documents.

Reported, not trained on: data20 `litany_all` and `psalms` (list-like liturgical text without values, natural lines).

### Text normalisation (every control)

Unicode NFKD, long s to s, combining marks removed, lower-cased; TCP end-of-line hyphen glyphs joined; tokens are maximal runs of `[a-z0-9]` (so `xiii. s. iiii. d` gives the four tokens `xiii s iiii d`). The units of a token (for the unit-level feature) are its characters. Voynich units are the 10b glyph units.

### Lines

Each document is a sequence of units (entries, recipes, paragraphs, verses, headings). Every unit is written into lines the way a scribe fills a page: a new unit starts a new line; each line has a capacity drawn from the words-per-line distribution of `voynich_running` 10b (seed 6301 + document index); when the capacity is reached the unit continues on the next line. A short entry is one line; a long paragraph wraps. Lines with no token are dropped. Each document is capped at its first 1,500 lines. The Voynich text keeps its own lines.

## 2. Genre signatures (computed on the transcription only)

Computed on blocks of 100 consecutive lines (non-overlapping within a document; a remainder under 100 lines is dropped; a document with fewer than 100 lines is not used, which is why the three short TCP tables are pooled). "Excess" means the observed value minus the mean of 20 within-block shuffles that permute all tokens of the block across positions while keeping every line's length (seeded).

| Feature | Definition | Expected in a price list |
|---|---|---|
| F1 END_TOP | share of line-final tokens (lines with >= 2 tokens) whose type is one of the block's 5 most frequent line-final types; excess | high (unit signs, "d", "s") |
| F2 START_TOP | the same at line start; excess | high if entries open with "Item"/numbers |
| F3 END_EXCL | share of line-final tokens whose type is end-exclusive in the block (>= 3 occurrences, >= 60% of them line-final); excess | high (a value column) |
| F4 START_EXCL | the same at line start; excess | moderate |
| F5 END_UNIT_TOP | share of line-final tokens whose last unit is one of the 2 most frequent last units of line-final tokens; excess | high |
| F6 END_REPEAT_ADJ | share of adjacent line pairs (both >= 2 tokens) with the same final token; excess | high (runs of the same unit) |
| F7 PENULT_TOP | share of second-to-last tokens (lines with >= 3 tokens) among the 5 most frequent second-to-last types; excess | high (numerals before the unit) |
| F8 HEAD_UNIQUE | share of lines with >= 3 tokens whose second token occurs only once in the block; excess | high (each item named once) |
| F9 ADJ_OVERLAP | log of mean Jaccard of the type sets of adjacent lines over the mean for all line pairs in the block | near 0 or above (sorted items) |
| F10 LEN_CV | coefficient of variation of tokens per line | depends on entry lengths |
| F11 SHORT | share of lines with <= 2 tokens (headings, labels, short entries) | moderate |

Numerals (descriptive, controls only, not features): share of numeral tokens (arabic digits or valid roman numerals) among the line-final column tokens of each list document, and the share of the 10 most common numeral values among all numerals (roundness). The Voynich text has no numeral notation, so this cannot be computed for it and is not used for any decision.

## 3. Classifier and positive control

- Standardised features (training mean and sd), L2 logistic regression (penalty 1.0 on standardised weights, intercept free), class-balanced sample weights.
- **Primary: binary LIST (the six list documents) vs OTHER (recipe, herbal, prose).** Secondary: 4-class multinomial (list, recipe, herbal, prose) with the same penalty.
- **Evaluation: leave one document out.** All blocks of the held-out document are predicted by a model trained on the others. Reported: block-level balanced accuracy, per-document mean P(list), 4-class confusion matrix.
- **Gate G1 (must pass before any Voynich placement is read):** binary block-level balanced accuracy >= 0.80, and at most one list document with mean P(list) <= 0.5.
- **Gate G2, simulated catalogue on the Voynich skeleton** (not in training; seed 6302): every line of `voynich_running` keeps its word count n; word 1 is an item head drawn uniformly from Voynich types with 2-20 occurrences; the last two words are a quantity word drawn from 8 fixed Voynich types (Zipf, s = 1) and a unit word drawn from 4 fixed m- or g-final Voynich types (Zipf); the middle words are drawn from the Voynich unigram distribution; lines of 1-2 words get head (+ unit). G2 passes if >= 80% of its blocks get P(list) > 0.5. A weaker variant with the value column on a random 50% of lines is reported (sensitivity), not gated.
- **Negative controls (must be read before Voynich):** Timm-style fake on the voynich_running skeleton (`sf23.nulls.timm_tokens`, seed 63), substitution-encrypted Bede (fixed letter key, seed 1), Bede and Dante (already in LODO). Timm and encrypted Bede should get mean P(list) < 0.5. If Timm gets >= 0.5, any Voynich "list" placement is labelled **not specific** (line-local copying alone produces it).
- **Shuffled-Voynich null:** voynich_running with tokens shuffled within each page (line lengths kept), 30 seeds; same blocks and model. Reported per section: null mean, sd, z, ratio of the section's mean P(list).

## 4. Voynich placement

Model trained on all control blocks (G1 configuration). Cells: herbal A, herbal B, biological, stars, pharmaceutical, text_only (lines with `se` and `cu` from 10b); cosmological + astronomical (about 160 lines) reported descriptively; the whole text. Per cell: mean P(list) over its non-overlapping blocks; uncertainty from 1,000 pseudo-blocks of 100 consecutive lines with uniform random start (circular within the cell's ordered lines, seed 6303): mean and 90% interval; 4-class mean probabilities; nearest genre centroid in standardised feature space.

**Verdict per cell** (only if G1 and G2 pass):
- **catalogue-like:** mean P(list) > 0.5, 90% interval above 0.5, z >= 3 against the shuffled-Voynich null, and the 4-class argmax is list.
- **not catalogue-like:** mean P(list) < 0.5 and 90% interval below 0.5.
- **undetermined:** anything else.
**Overall:** supported if at least 4 of the 6 main cells are catalogue-like; partial if 1-3; not supported if none. If Timm is classified list, a "catalogue-like" result is reported as not specific. If G1 or G2 fails, the round is **uninformative** on genre and only the descriptive tables are reported.

## 5. Is line-final m/g a value column?

Defined the same way for every document and Voynich cell, on all lines with >= 2 tokens (not blocks):
- **column types:** types with >= 5 occurrences and >= 60% of them line-final.
- C1 coverage: share of lines ending in a column type.
- C2 closure: number of column types that cover 80% of column-ending lines, divided by the number of column-ending lines (small = closed class).
- C3 exclusivity: occurrence-weighted mean line-final share of the column types.
- C4 repetition: column-ending tokens per column type.
- C5 penultimate closure: top-10 type coverage of second-to-last tokens on column-ending lines minus the same on other lines (numerals before a unit give a positive value).

For Voynich, the same five numbers are also computed for the **m/g class** (tokens whose last unit is m or g) in place of the column types: C1 = share of lines ending in an m/g token, C3 = share of m/g tokens that are line-final, C2/C4/C5 over m/g-ending lines. The shuffled-Voynich null (30 seeds) is given for C1 and C3.

**Rule:** m/g behaves like a price-list value column if each of C1, C2, C3 and C5 lies inside the range [min, max] of the list documents' column values (C4 reported); **partly** if 2 or 3 of them do; **not** if 0 or 1. The same rule is applied to each prose, recipe and herbal document's column as a check (they should mostly fail it).

## 6. What would change the reading

- A catalogue-like placement with Timm also list-like: not specific.
- A list placement that is not above the shuffled-Voynich null: the list-likeness comes from vocabulary, not from line structure, so it is not catalogue evidence.
- All placements are resemblances on eleven layout signatures. None would show that any word is an item, a price or a unit.

## Outputs

`scripts63/` (code, this file, `REPORT63_CATALOGUE.md`), `data63/` (`SOURCES.md`, built units; `data63/raw/` not in git), `results63/*.json`.
