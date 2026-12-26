> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 62 preregistration: d / one-loop gallows / two-loop gallows as unit signs of increasing denomination (text side)

Written 2026-11-21, before any round-62 measurement on Voynich or on the controls. Refs #170 #111 #169. Round 61 (`scripts61/`, in parallel) does the **shape** side (is f/p an 8 + staff + bar). This round is the **text / quantity** side only: if `d`, the one-loop gallows and the two-loop gallows were weight or money signs of increasing size, would the words that carry them be distributed in the text the way unit signs are distributed in a real recipe text? Deviations go in a dated "Deviations" section of the report, never silently.

Looked at before writing (feasibility only, no test statistic computed): the voynich_running 10b token counts by section (35,070 tokens; stars 11,643, herbal 11,550, biological 6,259, pharmaceutical 2,339, text_only 2,297, cosmological 703, astronomical 279), the unit counts (d 11,603; k 9,221; f 183; ckh 864; cfh 66; t 4,242; p 600; cth 887; cph 198) and the word shares of the tier classes defined below by section (tier 0/1/2/3 = 34% / 21% / 29% / 17% book-wide). For the positive control, the whole-book counts of the unit words in the Culpeper text (pound(s) 616, ounce(s) 1,012, drachm(s)/dram(s) 1,022, scruple(s) 121, grain(s) 93; this includes commentary and front matter) and its division structure (catalogue of simples, catalogue of compounds). Nothing else.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

Context: he reads `d` (the 8) as a unit sign, `f` (8 + stem + hook) and the flourished `p` (two 8s sharing a base + stem + flourish) as higher denominations, and links them to the apothecary weight signs (dram ʒ ≈ a capped 3 ≈ an open 8; ounce ℥ = dram + an extra stroke; pound ℔). Apothecary system: 20 grains = 1 scruple ℈; 3 scruples = 1 dram ʒ; 8 drams = 1 ounce ℥; 12 ounces = 1 pound ℔.

Prior rounds: round 34 (time/value log: not supported), round 38 (`ckh` as pound sign: section effect only, no recipe-slot behaviour; `d` lowest in pharmaceutical), round 33 (gallows nubs). Nothing here assigns a value, a unit or a meaning to any glyph, whatever the outcome.

## Data and classes

- **Voynich:** `lib10.load_corpus("voynich_running", version="10b")` (paragraph text). Lines = transcription line `ln`; adjacency = same line, no `brk` flag (lib10 rule).
- **Tier of a word** (fixed now): the maximum over its units of: `d` → 1; one-loop gallows `k`, `f`, `ckh`, `cfh` → 2; two-loop gallows `t`, `p`, `cth`, `cph` → 3; anything else → 0. A word with tier ≥ 1 is a **unit-class word**. Bench forms go with the gallows they contain. Two variants are reported, not gated: *plain* (only `d`, `k`/`f`, `t`/`p` count; bench forms → 0) and *exclusive* (words containing units of more than one tier family are dropped).
- **Recipe-like sections** (fixed now): `pharmaceutical` + `stars` (the "recipes" quires f103-f116). **Other**: herbal, biological, astronomical, cosmological, text_only. Every P1 number is also given per section.

## Positive control (real recipe text): Culpeper, *Pharmacopoeia Londinensis, or The London Dispensatory* (London 1653)

- EEBO-TCP Phase 1 transcription A35381 (public domain / CC0, https://github.com/textcreationpartnership/A35381), fetched to `data62/raw/`. It is the English translation of the London College of Physicians' antidotary with Culpeper's commentary. It has a **catalogue of simples** (lists of herbs, roots, barks by property: the herbal-like part, TCP `div type="catalogue_of_simples"`) and a **catalogue of compounds** (the compound recipes with quantities, `div type="catalogue_of_compounds"`). No medieval Latin antidotarium with apothecary signs kept as characters was found in a machine-readable public-domain transcription (the TCP Countess of Kent text A47264 writes units almost always as words; Celsus in `data38/` uses one dominant unit, the denarius, so it cannot test an ordering of three denominations). This is a limit: the control is 17th-century English, not a 15th-century Latin recipe text.
- **Tokens:** text of those two catalogues only (front matter, weights table, disease index dropped), lowercased, split on non-letters; TCP gaps dropped. **Unit words become one sign token each:** pound/pounds/lb → ℔ (tier 3), ounce/ounces → ℥ (tier 2), drachm/drachms/dram/drams → ʒ (tier 1); scruple(s) → ℈ and grain(s) → gr are unit tokens too but are not in the three-tier ordering (tier 1 is the dram, the sign the project owner names; ℈ and gr get tier 0.5 and 0.25 for P2 so that "larger before smaller" is still defined for them; for P1a they are reported separately).
- **Pages** = TCP page breaks (`pb`), each page labelled simples or compounds by the catalogue it falls in. **Lines** = consecutive pseudo-lines of L tokens within a page, L = round(mean words per line of the Voynich recipe-like sections), computed by the script. **Recipe section** = compounds pages.
- **P4 recipe units** = the innermost `div` inside the compounds catalogue.
- **Requirement:** a prediction is applied to Voynich only if this control passes it (thresholds below). If it fails, that prediction is labelled "uninformative" and the Voynich number is reported as descriptive only, outside the verdict.

## Pipeline check: simulated recipe text on the Voynich skeleton

The voynich_running 10b skeleton (pages, sections, words per line) is filled by a generator (seed 62): on recipe-like pages, lines are built from entries "ingredient UNIT NUMBER" (ingredient from a 1,500-type Zipf vocabulary, NUMBER from 8 types, UNIT tier 1/2/3 with probabilities 0.5/0.3/0.2, and with probability 0.3 an entry carries a compound quantity written largest unit first) with filler words in between; on other pages, filler text with unit tokens at one fifth the rate. It must pass P1b, P2 and P3; if not, the code is wrong and nothing is reported until it is fixed.

## P1: frequency and concentration

- **P1a (descriptive, no gate):** token counts of tier-1, tier-2, tier-3 words and their order, per section and pooled recipe-like; the share of all tokens that are unit-class. Culpeper: counts of ʒ, ℥, ℔ (and ℈, gr) on compounds pages and the unit-token share. The comparison of shares is stated, not tested (a glyph-frequency order has no null).
- **P1b (gated): concentration in recipe-like pages.** Statistic D = share of tokens that are unit-class on recipe-like pages − the same share on the other pages (pooled). Two Voynich statistics: (i) all unit-class words (tier ≥ 1), (ii) `d` words (tier = 1). Null: page-label permutation, the recipe-like label moved to a random set of pages of the same size, 10,000 permutations, seed 62; one-sided (enrichment) p = (1 + #{null ≥ obs}) / 10,001; z and ratio reported. Control: D for Culpeper unit tokens, compounds vs simples. **Control pass:** p < 0.01.
- **Reported, not gated:** the same D within Currier A pages only (pharmaceutical vs herbal A, text_only A) and within Currier B only (stars vs biological, herbal B), since pharmaceutical is all A and stars is all B; tier 2 and tier 3 separately.

## P2: larger before smaller within a line

- For each line, the sequence of unit-class tokens in order; every ordered pair (a before b, not necessarily adjacent) with different tiers is **descending** if tier(a) > tier(b), else **ascending**. S = (desc − asc) / (desc + asc), pooled over lines. Primary scope: recipe-like sections (Voynich) / compounds pages (control). Secondary (reported): whole book, adjacent unit pairs only, each section.
- Null: within-line shuffle of word order (equivalently a uniform random permutation of the unit tokens of each line), 10,000 permutations, seed 62; one-sided p for S > null.
- **Control pass:** p < 0.01. (Not assumed: 17th-c. English recipes list ingredients, each with its own quantity, so the control may fail; then P2 is uninformative.)

## P3: quantity slot ("ingredient UNIT NUMBER" or the reverse)

- For a class X and a direction (previous word / next word, same line, no brk): H_obs = plug-in Shannon entropy (bits) of the neighbour word types of X's tokens. Null: within-line shuffle, 1,000 permutations, seed 62. Normalised gain g = (mean H_null − H_obs) / mean H_null. The **closed side** is the direction with the larger g; the other is the **open side**.
- **Classes:** Voynich tier 1, tier 2, tier 3 (separately). Control: ʒ, ℥, ℔ (separately).
- **Specificity comparator:** 1,000 random comparator classes, each a set of non-unit word types (Voynich: tier-0 types; control: types that are not unit tokens) added in random order until the token count is within ±2% of X's count; their g on the same side is computed with 20 shuffles each. p_comp = (1 + #{comparator g ≥ g_X}) / 1,001.
- **Pass for a class:** shuffle z ≥ 3 for the closed-side gain AND p_comp < 0.01. **P3 passes** if at least one of the three classes passes after Holm over the three p_comp (α = 0.01). **Control pass:** at least one of ʒ, ℥, ℔ passes in the same way.
- **Open side (reported):** the open-side neighbour type-token ratio of X vs the comparator distribution (an "ingredient" side should be at least as varied as the comparators).

## P4: composite forms where a larger amount is expected (descriptive only)

- Voynich: tier-3 share among paragraph-initial words vs all other words, and among line-initial vs line-internal words; tier of the first unit-class word of each paragraph vs later ones. The known paragraph-initial gallows effect (Currier; rounds 10b/33) is a confound: this cannot separate "larger amount" from "decorated first letter". Control: share of ℔ among the first unit token of each recipe unit vs later unit tokens. A permutation p (paragraph-position labels shuffled, 10,000) is printed for information only.

## Standard controls (project rules)

- Bede (latin_bede), Dante (italian_dante), substitution-encrypted Bede (`substitution_encrypt`, seed 1) and the Timm-style fake (`sf23.nulls.timm_tokens` on voynich_running 10b, seed 62), plus the within-page shuffled Voynich (seed 20261117).
- Bede, Dante and encrypted Bede lie on the Voynich running skeleton; their pseudo pages are mapped back to the Voynich page they copy (`common38.control_with_meta`), so they carry that page's section. Their tiers are three distinct letters chosen greedily: the letter whose word-containing share is closest to the Voynich share of words containing `d`, then for the one-loop family, then the two-loop family (shares computed by the script). Timm uses the Voynich EVA definitions directly.
- Expectations: languages and encrypted Bede fail P1b (page sections are arbitrary for them) and P2; Timm fails P2 and P3-comparator (or, if it passes, the corresponding Voynich pass is labelled "reachable by local self-copying"); within-page shuffled Voynich fails P2 and P3 (P1b is unchanged by construction). A control that passes where it should not is reported and the matching Voynich result is downgraded to "not specific".

## Multiplicity and verdict

- Gated Voynich tests: P1b(i), P1b(ii), P2, P3, only those whose positive control passed. Holm across them at α = 0.01 (P3's internal Holm over three classes is done first, its smallest adjusted p enters this family).
- **Supported (denomination-like text behaviour):** at least two of P1b, P2, P3 pass (P1b counts once if either statistic passes), the controls behaving as required.
- **Partly:** exactly one passes.
- **Not supported:** none passes.
- In every case: no value, unit or meaning is assigned to `d`, `k`/`f` or `t`/`p`; a pass would show recipe-sign-like distribution only.

## Symbol Lab

A handwritten apothecary-signs set is being built by round 61 (`data61/apothecary_hand/`, in progress at the time of writing), and typeset ℞ ℥ ʒ ℈ ℔ already exist in `data32/apothecary/`. This round does not build a duplicate set.

## Files

`scripts62/common62.py` (tiers, corpora, tests), `620_fetch_culpeper.py`, `621_build_culpeper.py`, `622_controls.py` (positive control + simulation), `623_voynich.py` (P1-P4 + standard controls), `624_verdict.py`; results in `results62/`; report `scripts62/REPORT62_DENOMINATIONS.md`.
