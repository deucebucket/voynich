> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 99: Voynich glyph shapes vs alchemical signs (issues #183, #181, #123)

## Verdict

- **No alchemical sign set is closer to the Voynich glyphs than the letters of unrelated scripts.** This holds for the Unicode signs (17th-18th c. table forms), for signs from a dated 10th-11th c. Greek manuscript, and for signs from a 1478 copy. It holds for the 28 core glyphs (with qo as one unit) and for the 72 f57v ring signs. All 6 primary tests give Holm p >= 0.71 (raw p 0.12-0.87; ratio to the null 0.91-1.05). The set-level positive controls pass, so the test can see a set that holds the shapes: a script derived from alchemical signs is recovered at p = 0.0005 for every set, and 10 planted glyph copies are found at p = 0.001.
- **No named pair passes.** Of 18 named tests, none is closer than complexity-matched null letters after Holm. The lowest is **retort ↔ d**: raw p 0.006, Holm 0.11; the Unicode retort is the 2nd-nearest of 123 signs to d, and fast-hand gives p 0.13. Repeated on the round-95 v3 masters (robustness, not in the family), it gets stronger: p 0.0005, and the retort is the nearest of all 123 signs; fast-hand p 0.057. This is the one consistent nominal signal of the round. It is a lead on one generic loop-on-a-neck shape, not a certified match. **Tin ore ↔ qo:** p 0.31 (Unicode), 0.42 (pre-1450 form), rank 32 of 123. **Jupiter/tin ↔ q:** p 0.15 (Unicode), 0.59 (pre-1450 tin), 0.97 (pre-1450 Jupiter). **Distill ↔ ring v:** p 0.25. **Distill ↔ f1r red V:** p 0.72. **Sublimation and precipitate ↔ cth/ckh:** p 0.55-0.97. **Dissolve ↔ hooked f:** p 0.41.
- **The named-case gate (PC3) failed.** Only 7 of 16 named target signs, warped and turned, were found by their own pair test (needed 80%). So a negative named result says nothing where that target's own control failed: tin ore (Unicode), sublimation, precipitate, dissolve, and the Jupiter sign of the Greek lists. Where the control passed (tin/♃, pre-1450 tin and tin ore, distill, retort, GUM), the result stands as "not closer than null letters".
- **GUM ↔ the split bench-gallows opener (exploratory, the project owner: [project hypothesis, see Research Questions in the ledger]): not closer.** The f30v.1 opener cut whole: p 0.27; it matches GUM only turned 85 degrees, and its distance (D 1.40) is larger than a typical random letter pair (D 1). The four usable openers together: p 0.73. The @132 + s + @133 composite: p 0.82. No GUM form was found in any dated source; the Unicode GUM comes from the 17th-18th c. tables.
- **The dated reference set exists now.** 113 signs were cut, with citations, from Berthelot's 1887 plates of two manuscripts. 89 are from the Marc. gr. 299 sign lexicon (10th-11th c., pre-1450); 24 are from BnF gr. 2327 (1478). They are in the Symbol Lab with the Unicode set.

- **Exploratory addenda.**
  - **B (the project owner's equation B, weight sign over a star label): zodiac star labels are not closer to the handwritten weight signs than paragraph words or other labels.** Reading-orientation policy: p 1.0, and its planted control passes. The named label f72r1.4 sits at the 57th percentile of paragraph words.
  - **C (the project owner's equation C, ckh against a flipped libra sign): ckh is not closer to the libra forms than null letters** (p 0.57). One raw fast-hand-only signal, cfh vs one blotchy libra crop (p 0.0002), is a lead, not a match.

Shapes only. No sign is read as a letter, and no glyph is given a meaning.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

Seen by eye before testing (coordinator and the project owner, not certified):
- tin ♃ and the medieval Jupiter "4" look like q;
- tin ore 🜩 looks like "4o", that is, qo;
- distill 🝠 looks like the f57v ring v and the f1r red V;
- sublimation and precipitate look like the bench gallows;
- dissolve looks like the hooked f;
- retort looks like d;
- GUM looks like the split bench opener.

## Sources

| Set | Items in tests | Object | Date | pre1450 | Reproduction | Licence | URL |
|---|---|---|---|---|---|---|---|
| U: Unicode alchemical block U+1F700-1F773 + 7 planet/metal signs | 123 | Unicode compilation of 17th-18th c. tables (Valentini 1704, 1755 *Oraculum* and others) | forms 17th-18th c.; per-sign date not verified | no / unverified | Noto Sans Symbols outlines (`data32/alchemical`, `data32/planetary_zodiac`) | SIL OFL 1.1 | https://www.unicode.org/charts/PDF/U1F700.pdf |
| Dpre: Venice, Marc. gr. 299, sign lexicon ff. 6-7 | 85 | Greek alchemical corpus | end 10th / start 11th c. (Berthelot). Some signs on the plates were added in the 13th-15th c.; only each row's first (original) sign was cut | yes | Berthelot, *Collection des anciens alchimistes grecs*, Introduction (Paris 1887), Planches I-III, photo-engraved | public domain | https://archive.org/details/collectiondesanc01bert |
| Dlater: Paris, BnF gr. 2327, ff. 17r-17v | 22 | Greek alchemical corpus, inline signs in running text | copied 1478 | no | same, Planches V-VI | public domain | same |
| Apparatus figures (Marc. gr. 299; BnF gr. 2325, 13th c.; BnF gr. 2327) | 0 (Symbol Lab only) | drawings of stills and alembics | 10th-15th c. | mixed | Berthelot's own tracings, figs 15-17, 19, 37 | public domain | same |

- **Symbola was not used.** Its licence ("free for personal use" since v9) is not as open as OFL.
- **Not found:**
  - no Latin pre-1450 sign table;
  - no printed 17th-18th c. table with per-sign labels (the Wellcome Goussier plate has no labels; Ashby 1799 is the new nomenclature, not alchemical signs);
  - no dated sign for distill, precipitate, dissolve, retort or GUM. The Greek lists have apparatus drawings instead, and those are not signs.
- **The Greek lists label signs their own way.** In Marc. gr. 299 the Zeus/Jupiter sign is glossed *electrum*, and the sign glossed tin looks like the Hermes/Mercury sign. Each sign's `sign` field follows the source's gloss.
- Full per-item records are in `data99/alchemical_dated/index.json` and its README, which also lists the searches that found nothing.

## Method (PREREG99)

**Metric.** Round-45 combined distance D: shape plus stroke structure. D = 1 is a typical random letter pair.

**Freedom.** The 144 transforms (mirror or not, then rotation in 5-degree steps) are applied to the query. References stay upright, so every set and the null letters get the same freedom.

**Null.** 1,140 letters from 35 unrelated scripts. Each test is complexity-matched: skeleton-length quintile x has-hole x has-junction.

**Renderings.** Clean is primary; fast-hand is secondary.

**Queries:**
- 28 core v2 masters, with qo built from the q and o masters;
- 81 extended masters (secondary);
- 72 f57v ring-3 crops;
- 3 f1r red marks (secondary);
- 11 split openers (exploratory).

**Primary family.** 6 set-level permutation tests: {U, Dpre, Dlater} x {masters, ring}, B = 2,000, Holm.

**Named cases.** Best-of-k against k null letters drawn from the target forms' strata, B = 2,000. Holm runs over the 18 named tests that could be run.

**Bugs fixed during the run.** A target-dictionary bug crashed the first run before any distance was computed; it was fixed and the run restarted.

## Controls

| Control | Result | Gate |
|---|---|---|
| PC1 derived script, own set (U / Dpre / Dlater) | p 0.0005 / 0.0005 / 0.0005 (ratio 0.66 / 0.67 / 0.63) | **pass** |
| PC1 cross-source (reported) | Dpre→Dlater 0.004, Dlater→Dpre 0.002, U→Dpre 0.02, Dlater→U 0.05, **Dpre→U 0.85**, U→Dlater 0.25 | |
| PC2: 10 planted master copies among 60 null letters | p 0.001; the same 60 without the plants give p 0.29 | **pass** |
| PC3: named machinery (warped + turned target finds itself) | 7 of 16 (44%) | **fail** (need 80%) |
| Calibration: 35 null scripts as R | false-positive rate 2.9% at p < 0.05 (conservative, as in round 45) | |
| Negative control: Latin a-z as queries | ratio 1.09 / 1.22 / 1.26, p 0.94 / 1.0 / 1.0 (not closer, as expected) | |

PC3 per target:
- **Passed (p 0.002):** tin ♃ (U), pre-1450 tin and Hermes-tin, pre-1450 tin ore, distill (U), retort (U), GUM (U).
- **Failed:**
  - tin ore (U), p 0.22;
  - sublimation: U 0.67, Dpre 0.10, Dlater 0.06;
  - precipitate (U), 0.75;
  - dissolve (U), 0.08 and 0.21;
  - the Jupiter sign of the Greek lists: 0.26 and 0.31.

These failed targets are small or simple shapes (bars, a circle with a stroke, a crescent with a cross). Once warped and turned, they are as close to many null letters as to themselves.

The cross-source rows matter for interpretation. A script derived from the Greek 10th-11th c. forms would **not** be recognised by the Unicode set (p 0.85). The reverse direction is weak (p 0.02). The early Greek and the 17th-18th c. sign forms differ enough that a null against one tradition says little about the other. That is why both sets are tested.

The project's text controls (Bede, Dante, encrypted Latin, Timm, shuffled Voynich) do not apply to a shape comparison. The null-script letters and PC1-PC3 are the controls here, as in rounds 45, 61 and 92.

## Set-level results (primary family, clean, 144 transforms, complexity-matched)

| Set | Query group | T (mean nearest D) | null mean | z | ratio | p | Holm |
|---|---|---|---|---|---|---|---|
| U | masters (28) | 0.356 | 0.359 | -0.19 | 0.99 | 0.43 | 1.0 |
| Dpre | masters | 0.350 | 0.343 | +0.60 | 1.02 | 0.72 | 1.0 |
| Dlater | masters | 0.470 | 0.447 | +1.11 | 1.05 | 0.87 | 1.0 |
| U | ring (72) | 0.507 | 0.549 | -1.10 | 0.92 | 0.14 | 0.71 |
| Dpre | ring | 0.517 | 0.501 | +0.40 | 1.03 | 0.65 | 1.0 |
| Dlater | ring | 0.628 | 0.692 | -1.16 | 0.91 | 0.12 | 0.71 |

**Secondary results.** These are labelled secondary and cannot rescue the primary verdict.
- Plain, upright and fast-hand versions are all non-significant, with one exception: Dpre vs the extended masters, plain p 0.025 (matched 0.20).
- f1r red marks (n = 3), uncorrected: U upright p 0.04, Dlater matched p 0.035.
- Split openers vs U: p 0.07-0.20.

**Coherent-script comparison (exploratory).** Each set is compared with each of the 35 null scripts at 20 signs. Rank 1 would be the closest set:

| Set | Masters rank | Ring rank |
|---|---|---|
| U | 22 of 36 | 16 |
| Dpre | 4 | 7 |
| Dlater | 18 | 7 |

The early Greek signs sit among the closer alphabets, but within the spread (z -0.5 and -0.8).

## Named cases (clean, 144 transforms; Holm over 18)

| # | Target | Set | Voynich | D | null D | ratio | p | Holm | rank in set | PC3 of target | best transform |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N1 | tin ore 🜩 | U | qo | 0.83 | 0.88 | 0.94 | 0.31 | 1.0 | 32/123 | fail | mirror + 145 |
| N1 | tin ore (Marc. gr. 299) | Dpre | qo | 0.83 | 0.82 | 1.01 | 0.42 | 1.0 | 25/85 | pass | mirror + 115 |
| N2 | tin ♃ | U | q | 0.59 | 0.83 | 0.71 | 0.15 | 1.0 | 27/123 | pass | rot 25 |
| N2 | tin (Marc. gr. 299, two forms) | Dpre | q | 0.37 | 0.39 | 0.94 | 0.59 | 1.0 | 8/85 | pass | rot 335 |
| N2b | Jupiter sign (glossed electrum) | Dpre | q | 1.15 | 0.63 | 1.83 | 0.97 | 1.0 | 79/85 | fail | |
| N2b | Jupiter sign (glossed electrum) | Dlater | q | 1.02 | 1.08 | 0.94 | 0.64 | 1.0 | 17/22 | fail | |
| N3 | distill 🝠 | U | ring v (8 crops) | 0.85 | 0.90 | 0.95 | 0.25 | 1.0 | 1-14 (median 6) | pass | mirror + 285 |
| N4 | distill 🝠 | U | f1r red V (2) | 0.79 | 0.72 | 1.09 | 0.72 | 1.0 | 30, 71 | pass | mirror + 175 |
| N5 | sublimation 🝞 | U / Dpre / Dlater | cth | 1.30 / 0.96 / 1.30 | | 1.33 / 1.30 / 1.25 | 0.93 / 0.87 / 0.85 | 1.0 | 107 / 49 / 17 | fail | |
| N6 | sublimation | U / Dpre / Dlater | ckh | 0.80 / 0.83 / 1.30 | | 1.05 / 1.30 / 1.50 | 0.66 / 0.87 / 0.97 | 1.0 | 71 / 47 / 18 | fail | |
| N7 | precipitate 🝟 | U | cth | 1.26 | 0.99 | 1.27 | 0.93 | 1.0 | 105 | fail | |
| N8 | precipitate 🝟 | U | ckh | 0.73 | 0.76 | 0.97 | 0.55 | 1.0 | 58 | fail | |
| N9 | dissolve 🝡 🝢 | U | f_hook | 0.67 | 0.70 | 0.96 | 0.41 | 1.0 | 42 | fail | upright |
| N10 | retort 🝭 | U | d | **0.32** | 0.66 | **0.49** | **0.006** | 0.11 | **2/123** | pass | upright |

- **Not available in the dated sets:** distill, precipitate, dissolve, retort and GUM have no dated sign. Tin ore, tin and the Jupiter sign have no 1478 form.
- **Upright and fast-hand versions of N10:** upright p 0.012, fast-hand p 0.13. The retort ↔ d match is the only nominal signal. It does not survive Holm or the fast-hand rendering. Only 0.3% of null letters are closer to d than the retort is. The shape behind it is a loop on a curved neck, which is generic.
- **N3, ring v:** the Unicode distill is the nearest of 123 signs for one of the 8 crops, and in the top 6 for half of them. Null letters of the same complexity are about as close (p 0.25). So the eye's impression is fair, but this shape is not special to the distill sign.

## Robustness: font v3 masters (round 95; deviation, v3 merged during this round)

`scripts99/998_v3_check.py` reruns the masters group (27 core glyphs + qo, built the same way) with the v3 VoynichWorkshop masters against the same references, nulls and strata (`results99/v3_check.json`).

**Set level (matched, 144 transforms):**

| Set | clean ratio | clean p | fast ratio | fast p |
|---|---|---|---|---|
| U | 1.00 | 0.54 | 1.01 | 0.63 |
| Dpre | 1.05 | 0.93 | 1.04 | 0.87 |
| Dlater | 1.00 | 0.51 | 1.02 | 0.69 |

Same verdict as v2: not closer.

**Named cases on v3 (clean / fast):**
- retort ↔ d: **0.0005** (rank 1 of 123) / 0.057
- tin ore ↔ qo: U 0.66 / 0.10; Dpre 0.27 / 0.07
- tin ♃ ↔ q: 0.15 / 0.15
- pre-1450 tin ↔ q: 0.91 / 0.99
- Jupiter sign (Dpre) ↔ q: 0.41 / 0.06
- sublimation and precipitate ↔ cth/ckh: 0.24-0.98
- dissolve ↔ hooked f: 0.21 / 0.76

Only retort ↔ d is consistently low.

## Exploratory: GUM (U+1F749) and the split bench-gallows openers (not in Holm)

| # | Voynich | D | null D | ratio | p (clean) | upright p | fast p | rank of GUM in U | best transform |
|---|---|---|---|---|---|---|---|---|---|
| E1 | f30v.1 opener `{c@132;h}s{c@133;h}`, cut whole | 1.40 | 1.58 | 0.88 | 0.27 | 0.13 | 0.30 | 33/123 | rot 85 |
| E2 | 4 usable openers (f30v.1, f100v.14, f102r2.16, f99v.37) | 1.87 | 1.80 | 1.04 | 0.73 | 0.39 | 0.82 | 33, 95, 111, 80 | |
| E3 | @132 + s + @133 composite (v2 at132, s, at196) | 2.58 | 2.37 | 1.09 | 0.82 | 0.78 | 0.82 | 111 | |

- The six partial crops (pale stems broken, or a neighbouring line inside the box) give D 2.6-5.4, with GUM ranked 113-117 of 123 (listed in `named.json`).
- **Earliest GUM form found:** none. There is no gum sign in Marc. gr. 299 Pl. I-III or BnF gr. 2327 Pl. V-VI (Berthelot has "gomme" only inside recipe text). The Unicode GUM comes from the 17th-18th c. tables.
- These multi-letter constructions are much more complex than any single sign. Their distances to everything are above 1, so "not closer than null letters" here also means that nothing in either pool is close.
- Crops: `data99/split_openers/` (`scripts99/995_split_openers.py`).

## Addendum B (exploratory, PREREG99B): zodiac star labels vs handwritten weight signs

**The project owner's Symbol Lab equation B (weight sign over a star label):** the held star `71v_and_72r_17` + Cappelli's oncia `cap424_oncia_xv`, rotated 75 degrees, flipped vertically, scaled 0.2, laid over the label beside the star. On orientation, the project owner (verbatim): [project hypothesis, see Research Questions in the ledger]

**Result: zodiac star labels do not resemble the weight signs more than ordinary words do. They are farther.**

**Data.** 163 zodiac labels were cut (`data99/word_crops`, 104 high/medium confidence; 136 of the 299 ZL `Lz` loci could not be cut cleanly). Baselines: 141 non-zodiac labels and 265 paragraph words, matched on length bins. References: the 16 handwritten weight-sign forms of `data61/apothecary_hand`.

**Orientation.** Every crop was turned to reading orientation before matching. Its baseline axis (ink principal axis) was resolved to a direction by the ring rule: tops point out of the wheel; for the named label, ring angle 12.5 and baseline 5.9 degrees.

**Two freedom policies.** **full** = 144 transforms; **reading** = within 10 degrees of 0 or 180 of the reading baseline, with or without mirror.

| Test (W_all, clean) | policy | zodiac mean S | baseline mean S | ratio | p (one-sided, zodiac closer) |
|---|---|---|---|---|---|
| T1 zodiac vs paragraph words | full | 1.665 | 1.237 | 1.35 | 1.0 |
| T1 | reading | 2.016 | 1.648 | 1.22 | 1.0 |
| T2 zodiac vs other labels | full | 1.665 | 1.249 | 1.33 | 1.0 |
| T2 | reading | 2.016 | 1.609 | 1.25 | 0.99 |
| PC planted (the project owner's construction on 60 paragraph words) | full | 1.162 | 1.237 | 0.94 | **0.088: fails** the gate |
| PC planted | reading | 1.430 | 1.648 | 0.87 | **0.001: passes** |
| PC whole weight signs (warped, turned) | full / reading | 0.256 / 0.445 | | 0.21 / 0.27 | 0.0001 / 0.0001: pass |

- **The other sets agree.** W_pre (4 forms), W_xv (9) and W_later (3), fast-hand, and all confidences included give the same picture: ratio 1.19-1.53, p >= 0.98.
- **The labels are not just noisier.** Zodiac crops sit farther from everything, null letters included (mean nearest null letter 0.71 vs 0.60 for paragraph words). Scaled by that, they are still not closer to the weight signs: S_W / S_null is 2.44 for labels vs 2.10 for words under full, 2.19 vs 2.04 under reading.
- **No group's nearest reference is a weight sign.** The share is 0% for zodiac labels and paragraph words, 1.4% for other labels, 42% for the whole-sign control.
- **The full policy cannot see the construction.** Under full rotation freedom the whole-word metric cannot see a small sign laid into a word (planted p 0.088), so the full-policy T1 says nothing about the project owner's construction. Under the reading policy the planted words are detected (p 0.001) and the zodiac labels are still not closer (p 1.0). That is the readout that answers the question.

**Named case, f72r1.4 `oaiin,ar,ary`.** This is the label beside star 71v-and-72r_17. It reads level and upright in reading orientation (the cropper's note said "upside-down"; the ring rule and the page image say upright).
- **Reading policy:** its nearest weight sign is Cappelli's uncia "VIII" form (mirrored, turned 10 degrees), D 1.72. The oncia `cap424_oncia_xv` is at D 2.15. 9% of null letters are closer. The label sits at the 57th percentile of paragraph words and the 33rd of zodiac labels.
- **Full policy:** nearest is the MS.683 z-form (mirror + 295), D 1.17; oncia best D 1.36.
- **The project owner's transform:** restated relative to the label's reading baseline (flip + 75 degrees), the oncia is at D 1.65 (one direction) or 1.48 (the other). Both are well above a typical random letter pair (D 1).
- The whole-word measure compares the whole label with the whole sign. The project owner's construction lays a small sign over part of the word; the reading-policy planted control shows that such a construction would have been detected.

**Image sheet.** `results99/labels_top.png` shows the 24 zodiac labels nearest a weight sign (full policy). The closest, f72r2.11 `okal` vs oncia at D 0.35, is a two-stroke fragment crop, not a whole word.

## Addendum C (exploratory, PREREG99C): bench gallows vs handwritten libra

**The project owner's Symbol Lab equation C (ckh against a flipped libra sign):** `lig_ckh` + the Wellcome MS.683 f. 36r libra `w683_36r_libra_a` (mid-15th c.), flipped vertically.

| Query | clean: best libra, transform | D | null D | p | fast-hand: D, p | D at the project owner's flip (libra_a) |
|---|---|---|---|---|---|---|
| cth | libra_a, mirror + 60 | 0.69 | 0.68 | 0.53 | 0.69, 0.61 | 0.77 |
| **ckh** | libra_d, rot 235 | 0.56 | 0.55 | 0.57 | 0.57, 0.22 | 0.98 |
| cph | libra_d, rot 60 | 0.79 | 0.80 | 0.48 | 0.52, 0.08 | 1.34 |
| cfh | libra_d, mirror + 160 | 1.05 | 0.87 | 0.88 | **0.29, 0.0002** (libra_b, mirror + 50) | 1.46 |

- **ckh is not closer to the libra forms than complexity-matched null letters.** Clean p 0.57; at the project owner's exact flip, D 0.98, about a random pair.
- **A libra form is the nearest of the 16 weight signs for cth, ckh and cph in both renderings,** and for cfh in fast-hand. The weight-sign set does not compete with the null letters, though.
- **One raw signal: cfh in fast-hand vs libra_b** (p 0.0002, ratio 0.47; survives a Bonferroni over the 8 rows). It is absent in clean (p 0.88). libra_b is one of the two crops that `data61` flags as heavy and blotchy after thresholding. Treat it as an unconfirmed lead about one pen-simplified crop, not a match.
- **Context (round 38).** ckh is enriched on the pharmaceutical pages, but as a swap with cth: the total bench-gallows count is unchanged. ckh words show no recipe-slot behaviour (not next to number-like tokens or label words). Round 38 called it a section effect, not a weight sign.

## Deviations

- **The word-crop `angle_deg` is an ink principal axis without up/down, not a by-eye baseline direction.** Its direction was resolved by the ring rule (zodiac) or by "nearer to level" (other labels), which is the PREREG99B fallback rule.
- **Fewer crops than planned.** 163 of about 299 zodiac labels and 265 paragraph words (not about 400) were usable; the crop agent's README gives per-locus reasons.
- **Font v3 (round 95) was merged while this round ran.** The prereg used v2; v3 is added as a robustness check (`998_v3_check.py`), not as a primary.
- **Addenda B and C ran in one script (`997_labels.py`).** Its first version (before the orientation rule) was never run.

## Files

- **Scripts** (in `scripts99/`):
  - `990_build_alchemical_dated.py`: dated set;
  - `991_symbollab_sets.py`: Symbol Lab;
  - `992_measure.py`: distances;
  - `993_tests.py`: tests;
  - `994_figure.py`: contact sheet;
  - `995_split_openers.py`: split-opener crops;
  - `996_label_crops.py`: word crops;
  - `997_labels.py`: addenda B and C;
  - `998_v3_check.py`: v3 robustness check;
  - `lib99.py`: shared code.
- **Preregistrations:** `PREREG99_ALCHEMICAL_SIGNS.md` (PR #385), `PREREG99B_LABELS_WEIGHT_SIGNS.md` (PR #388), `PREREG99C_BENCH_LIBRA.md` (PR #389).
- **Results** (in `results99/`): `set_tests.json`, `named.json`, `controls.json`, `per_query.csv`, `queries.json`, `refs.json`, `dist.npz`, `nearest.png`, `labels.json`, `labels_queries.json`, `labels_dist.npz`, `labels_top.png`, `v3_check.json`.
- **Data:** `data99/alchemical_dated/`, `data99/split_openers/`, `data99/word_crops/`.
- **Symbol Lab sets** (in `data32/symbollab_sets.json`): Alchemical signs (Unicode) 123, (dated, pre-1450) 89, (dated, later) 24.

## Limits

- **The reference forms are reproductions.** The Unicode outlines are modern font drawings of 17th-18th c. table forms. The dated forms come from 1887 photo-engraved facsimiles; Berthelot notes some later additions on the plates, and the cuts were binarised automatically.
- **Identity follows the sources' own glosses.** The Greek lists' conventions differ from the later ones: Jupiter = electrum, and tin is drawn like Mercury.
- **No Latin West pre-1450 sign table was obtained.** The pre-1450 evidence is the Greek Byzantine tradition only.
- **The named-case machinery fails on simple targets** (PC3 44%). For those targets, no answer is given.
- **Alchemical signs are generic geometry.** With 144-transform freedom, short strokes match something in every pool. Complexity matching removes only part of this.
- **The Voynich shapes are traces.** The masters are traces (several `fair`), the ring crops are about 40 px, and the split-opener crops are by-eye boxes.
- **A shape match is not evidence of contact, derivation or meaning.** A non-match does not exclude a sign system drawn in a tradition not represented here.
