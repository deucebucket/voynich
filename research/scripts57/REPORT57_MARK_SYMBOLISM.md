> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 57: what the parts of merchants' marks meant, and whether Bristol families differenced their marks (issues #181, #183)

Preregistrations, both merged before measuring: `scripts57/PREREG57_MARK_SYMBOLISM.md` (PR #253), and `scripts57/PREREG57B_CURLED_BAR_LIGCH.md` (PR #256) for the sub-test the coordinator added afterwards. Scripts: `scripts57/570_extra_sheets.py`, `owners57.py`, `571_family_tests.py`, `572_curled_bar_ligch.py`, `573_voynich_strokes.py`. Numbers: `results57/family_tests.json`, `groups.json`, `curled_bar_ligch.json`, `voynich_strokes.json`. This round assigns no meaning to any Voynich glyph or to any mark part. Where meanings appear below, they are what the sources say, sorted by tier.

The project owner (verbatim): [project hypothesis, see Research Questions in the ledger]

## Verdict

1. **No source reached here says what the number of crossbars, the cross on top, the orb or the streamer meant.** No period text (one written by mark users, before about 1700) that this round or its literature search could open explains any part of a merchant's mark.
   - The sign of four has four modern readings, none with a source: wool-stapler, "four corners of the globe", a sacred number, and the Staple. Hudd (1911) rejects the wool-stapler reading and gives counter-examples.
   - Chi-Rho appears as a reading of the 4 only on modern web pages. Jupiter and mast-with-yard readings did not turn up at all.
   - Homeyer (1870), the main scholarly survey, treats marks as property signs. He explains the small number of crossbars by how marks were carved ("eine Beschränkung auf wenige Querstriche", a limit to a few crossbars), not by symbolism.
   - So [project hypothesis, see Research Questions in the ledger] has **no period support in the sources reached**. That does not mean the parts were meaningless. It means nobody wrote the meanings down anywhere we can find. The two English surveys, Girling (1964) and Elmhirst (1959), could not be accessed.
2. **Adding or removing one stroke to mark a family member is documented, but mostly in late, rural sources.**
   - Homeyer §71 (pp. 188-191, checked in the archive.org OCR) collects cases where the heir to the house kept the father's mark unchanged and the other children changed it: they added a stroke ("einen Strich hinzu"), carried "einen Strich mehr oder weniger" (one stroke more or less), sometimes removed one, or added initials, a star or a small cross.
   - Most of these cases are 19th-century reports of rural house-mark custom: Rügen 1853, Harlingerland, Hiddensee, Graubünden, Tyrol.
   - The period items are a 15th-century Bavarian text (the son inherits the mark the father struck), the Icelandic Grágás (an inherited mark is used and is shared out with the estate), a Latin rule that heirs other than the main heir add something, and a Danzig receipt that calls a mark seal "meines Vaters oder mir angebornes Pitzier" (my father's or my own inborn seal).
   - For English merchants, Ewing (1850, quoted by Homeyer) says family branches kept the mark "with a slight difference, to prevent mistakes".
   - Homeyer also names families that kept one mark **unchanged** for generations.
3. **In Hudd's Bristol marks, family resemblance is weak, and later generations do not add bars.**
   - Bars rise with date (Spearman rho 0.151 over 434 dated marks, permutation p 0.0015), so every family test is compared against marks of the same era.
   - The method can see real resemblance: marks of the same person are much closer than chance (mean distance 4.5 parts vs 6.1, z -4.1, p < 0.0001).
   - Same-surname pairs of different persons are only a little closer than chance (5.5 vs 6.2, z -1.9, p 0.029). That p is within what shuffled owners produce: they give p < 0.05 in 10% of replicates, twice the nominal rate. So this is not counted as a finding.
   - Partners named in the same entry, and seals on the same deed, are not closer (p 0.87 and 0.92).
   - Within families the later person does not carry more bars: the mean change is +0.14 against +0.15 for random marks of the same eras (p 1.0). In only 1 of 36 pairs does the later mark contain the earlier one plus extra parts.
   - The positive control says the test would have seen it: when each later family member was given the previous member's mark plus one bar, both tests caught it in 99-100% of 200 simulations.
   - Office holders (Mayor, Sheriff, Bailiff and others) do not carry more bars (0.73 vs 0.82, p 0.32) or more signs of four (7% vs 4%, p 0.44).
   - The one family that looks like Homeyer's "a stroke more or less" is Thorne. Nicholas Thorne's mark is Robert Thorne the elder's mark **without** its streamer: a part removed, not a bar added.
4. **Voynich comparison (descriptive, parallel structure only).**
   - The Voynich has graded stroke series: runs of 1, 2 and 3 i's (2,423 / 4,080 / 173) and of e's (9,182 / 3,956 / 349); gallows with one loop vs two loops (66% k and f, 34% t and p); gallows with and without the left bar (f and p are 5.5% of gallows); ch vs sh (35% sh).
   - 69% of Voynich word types (frequency at least 2) have another attested type one stroke-step away: k/t, f/p, k/f, t/p, the bench pairs, ch/sh, or an i-run or e-run one longer or shorter. Random unit pairs give 43% ± 11% (z 2.5).
   - Latin (z 0.2), Italian (z 0.3) and the Timm fake (z -3.1) show no such excess. The planted Latin control is detected (z 5.35).
   - Among marks, 56% of dated marks have another mark one part away, mostly differing by an initial, a figure or a free cross.
   - Both systems show "the same base plus or minus one stroke". Nothing here says one came from the other.
5. **Sub-test B (the coordinator's retest of PR #254): curled crossbars are closer to `lig_ch` than straight bars, but part of that is just that they are curved. Hudd 139 is not special.**
   - Over 60 automatically cropped curled or hooked crossbars and 171 straight ones from all 434 dated marks, curled bars are closer to `lig_ch` (clean z -4.9, Holm p 0.0004; fast-hand z -2.7, Holm p 0.0048).
   - In the clean version only, curled bars are also closer to `lig_ch` than null-script letters of the same cell are (Holm p 0.0048; fast-hand Holm p 0.084).
   - The positive control (warped copies of `lig_ch` planted among the bars) is detected in both versions.
   - The negative control weakens the result. With a random null letter as the query instead of `lig_ch`, 2 of 10 runs also find curled bars closer than straight bars (p 0.003 each).
   - Hudd 139's own bar, cropped by the automatic rule, ranks 50 of 60 curled bars in the clean version and 14 of 60 in the fast-hand version.
   - Reading: as a shape class, curled crossbars look somewhat like `lig_ch`. The single exploratory match with 139 is not supported.

## A. What the sources say (tiers kept apart)

Tiers: **P** = period evidence (by or for mark users, before about 1700). **S** = scholarship (1800s on, with stated evidence). **X** = speculation (no period evidence). Quotes from Hudd were checked in the local scan of the 1911 volume. Quotes from Homeyer were checked in the archive.org OCR text. The rest come from the literature search (a separate agent pass) and are cited as it reported them.

| # | Source | Year | Tier | Access | What it says |
|---|---|---|---|---|---|
| 1 | A. E. Hudd, "Bristol Merchant Marks", Proc. Clifton Antiq. Club 7, introduction pp. 97-102 | 1911 | S (quotes P) | public domain; local scan `var/sources/clifton_proceedings_vol7.pdf` | Initials "were added, to make the matter easier". Whether "the V or double V-like base, the triangle, the crescent, or the circle had any particular meaning is not very clear" (p. 101). Reports and rejects the wool-stapler reading of the 4. Reads cross + streamers + circle as a ship's mast and hull (p. 113) |
| 2 | C. G. Homeyer, *Die Haus- und Hofmarken* | 1870 | S, quotes P and 19th-c. custom | archive.org `diehausundhofma00homegoog` (free) | Marks are property signs. Their forms come from carving technique, runes and the cross; "Beschränkung auf wenige Querstriche" (a limit to a few crossbars, for technical reasons). §71 covers inheritance and differencing (pp. 188-191) |
| 3 | J. Michelsen, *Die Hausmarke* | 1853 | S, quotes P (Grágás) | archive.org `diehausmarkeein00michgoog` (searched, not read in full) | Grágás: an inherited mark is used, and is shared out with the estate |
| 4 | Harl. MS 2259 (1454); Francis Thynne, Lancaster Herald (1605) | 1454, 1605 | P, via Hudd p. 99 | via Hudd | "Theys be non armys but a marke as marchaunts use, for eny man may take hym a marke": anyone could take a mark. Nothing on what the parts mean |
| 5 | W. C. Ewing, Norwich merchants' marks (Norfolk Archaeology) | 1850 | S | not fetched; via Homeyer pp. 36, 189 | Family branches "retained the same mark, but with a slight difference, to prevent mistakes". Additions to the cross or flag are "capricious" |
| 6 | E. Carus-Wilson, "Secular sculptures ... Cullompton", Medieval Archaeology 1 | 1957 | S (cites P wills) | Archaeology Data Service (free) | A 4-figure with a cross was "commonly used in the middle ages as merchant marks, sometimes in combination with a merchant's initials". Cloth marks were left in wills (1543) |
| 7 | Girling, *English Merchants' Marks* | 1964 | S | archive.org lending only (HTTP 401) | not read |
| 8 | Elmhirst, *Merchants' Marks* (Harleian Soc. 108) | 1959 | S | not free | not read |
| 9 | Wikipedia, "Merchant's mark" | live | X | free | The 4 as a simplified Chi-Rho; "Staff of Mercury"; protection of God and the saints. No period source for any of these |
| 10 | Cowanes Trust (Stirling), "The reversed four" | n.d. | X | free | "no definitive meaning"; Chi-Rho, a cross drawn without lifting the pen, warding off the Devil. No source |
| 11 | Devon Historic Graffiti; Raking Light; UEA "Logo Rewind" | n.d. | X | free (UEA seen only as a search snippet) | Derived from a cross; a Trinity triangle; the four cardinal virtues. No sources |

Per part:

| Part | Period evidence | Scholarship | Speculation |
|---|---|---|---|
| Sign of four | None on meaning. The form is on Lübeck seals by 1290 (Homeyer p. 145) and on a Salisbury Staple merchant's mark (Hudd p. 101) | Wool-stapler (Maclean 1893; Hudd rejects it because grocers, vintners, printers and priests used it too). "Four corners of the globe" (Willis, via Hudd). A sacred number (unnamed writer, via Hudd). The loop = the Staple (Duke; Hudd calls it "improbable", p. 102). "Merkurstab" is a shape name only (Homeyer p. 145) | Chi-Rho (9, 10); four virtues (11). No source found for Jupiter, St Andrew or mast-with-yard readings of the 4 |
| Cross on top | None on meaning | The Christian cross was a model that marks borrowed (Homeyer p. 144). Cross + streamers = a mast with banners (Hudd p. 113) | Protection, warding off evil (9, 10) |
| Orb / circle | None | Meaning "not very clear" (Hudd p. 101). A circle at the foot of a mast mark may be the hull (Hudd p. 113). Circles come in when marks were drawn rather than cut (Homeyer p. 147) | Globe or sovereign's orb: no source found |
| Streamers | None | A ship's banners (Hudd p. 113). "Fahnenträger" (flag-bearer) as a description only (Homeyer) | none |
| Number of crossbars | **None** | Few crossbars because straight cuts are easy to carve (Homeyer p. 144). Additions are "capricious" (Ewing, via Homeyer) | No source found that gives 1, 2 or 3 bars a meaning |
| Initials | Some marks are initials only (a seal of 1375 that is just "J.B.", Hudd p. 103) | Added "to make the matter easier" (Hudd p. 101). Used to tell related family marks apart (Homeyer p. 191) | none |
| Two-legged / W base | None | Meaning "not very clear" (Hudd p. 101). Named by shape only (Homeyer) | none |

Inheritance and differencing (Homeyer §71; OCR checked at pp. 188-190):
- **Rügen (informants, 1853).** Marks "gehen unverändert als Urzeichen mit dem väterlichen Hofe auf den ältesten Sohn über. Die übrigen Kinder fügen Beizeichen hinzu, so dass sich nach den Marken der Einzelnen ihre Verwandtschaft erkennen lässt". In English: they pass unchanged with the farm to the eldest son; the other children add extra signs, so that kinship can be read from the marks. The mark stays with the farm even when it passes to a son-in-law or a buyer.
- **Harlingerland.** The heir keeps the mark; his brothers and sisters "führen einen Strich mehr oder weniger im Mark" (carry one stroke more or less).
- **Graubünden and Hiddensee.** A brother adds a stroke.
- **Tyrol, Oberinntal.** "kommt ein Strich hinzu oder wird einer weggenommen" (a stroke is added or one is taken away).
- **Bavaria.** The other sons take the father's mark with a small change.
- **Schleswig (v. Stemann).** The son who gets the father's holding keeps the seal unchanged; the other son adds something.
- **Period items cited by Homeyer.** A Latin rule that the heir keeps the sign while the others receive it not plain but with something added (Höpingk; the OCR of this passage is damaged). The Monumenta Boica XXV (15th century): the son inherits the father's mark. The Grágás. A Danzig receipt ("meines Vaters oder mir angebornes Pitzier").
- **Counter-evidence in the same source.** Named families kept one mark unchanged across generations: Nyholf of Arnheim, Nettelbladt, and van den Bergh of Nijmegen (1590-1783).
- **Widows.** No case was found of a widow continuing her husband's mark.
- **Hudd's own Bristol cases.**
  - John de Cheddre the younger's mark "is a variation" of his grandfather's (no. 6). Hudd does not describe the difference.
  - No. 102 "may be the seal of his son" (the son of Robert Grateley, no. 94); "the chief difference" is that the cross at the bottom is missing. That is a part removed. No. 102 is undated, so it is outside the tests.
  - The marks of the elder and younger William Canynges are "not alike" (nos. 117, 235, 254).

## B. Tests on Hudd

**Material.** All 434 dated marks. 391 carry round-41 pass-1 labels. The other 43 (dated 1450 or later, not in round 41's sample) were labelled in this round before any statistic, with the same vocabulary, from sheets that showed only the Hudd number (`results57/labels57_extra.txt`).

**Definitions.** Bars = bs + bc + bh + bd (straight, curved, hooked and diagonal crossbars). Distance between two marks = the number of parts to add or remove to turn one into the other (the multiset symmetric difference; positions and the P:/Z: flags are dropped).

**Owners.** 305 of 434 marks have an extracted owner: 174 from Hudd's "seal/mark of", 37 from seal inscriptions, 2 from "seal of" in the text, and 92 from the first person named. They make 281 persons.

### B1 date

| Period | marks | mean bars | bars 0 / 1 / 2 / 3 / 4 | share 2+ | mean parts |
|---|---|---|---|---|---|
| 1250-1299 | 22 | 0.64 | 12 / 7 / 2 / 1 / 0 | 0.14 | 2.91 |
| 1300-1349 | 59 | 0.59 | 37 / 13 / 6 / 2 / 1 | 0.15 | 3.51 |
| 1350-1399 | 89 | 0.80 | 47 / 21 / 14 / 6 / 1 | 0.24 | 4.04 |
| 1400-1449 | 71 | 0.85 | 32 / 20 / 17 / 2 / 0 | 0.27 | 4.07 |
| 1450-1499 | 74 | 0.88 | 32 / 24 / 14 / 3 / 1 | 0.24 | 3.74 |
| 1500-1549 | 33 | 1.12 | 8 / 15 / 8 / 2 / 0 | 0.30 | 3.79 |
| 1550-1599 | 44 | 1.07 | 12 / 20 / 9 / 3 / 0 | 0.27 | 4.16 |
| 1600-1649 | 26 | 0.62 | 15 / 6 / 5 / 0 / 0 | 0.19 | 4.46 |
| 1650-1699 | 11 | 1.00 | 6 / 1 / 3 / 0 / 1 | 0.36 | 3.73 |
| 1700-1749 | 4 | 2.00 | 1 / 1 / 0 / 1 / 1 | 0.50 | 5.00 |
| 1750-1799 | 1 | 0.00 | 1 / 0 / 0 / 0 / 0 | 0.00 | 2.00 |

- Spearman bars vs year: rho 0.151 (null sd 0.048, z 3.18, p 0.0015).
- Staff marks only: rho 0.134, p 0.020.
- Without diagonal bars: rho 0.141, p 0.0037.
- Part count vs year: rho 0.134, p 0.0058.

Bars rise from about 0.6 per mark before 1350 to about 1.1 in 1500-1599. The 1600s are lower again (0.62), so this is a drift from the medieval to the Tudor period, not a steady trend. The share of marks with 3 or more bars is 0-8% in every period with at least 20 marks (0% in 1600-1649).

### B2 family and partner similarity

Null: each mark in a group is replaced by a random mark from the same 50-year bin (10,000 draws). `p` is one-sided (closer than chance).

| Group | pairs | mean distance | null mean ± sd | z | p | share at distance ≤ 1 (null) | Jaccard p | p without "similar" entries |
|---|---|---|---|---|---|---|---|---|
| G1 same person (reference) | 33 | 4.55 | 6.08 ± 0.37 | -4.14 | < 0.0001 | 0.06 (0.011) | 0.0008 | 0.0002 |
| G2 same surname, different persons | 39 | 5.51 | 6.21 ± 0.37 | -1.87 | 0.029 | 0.05 (0.008) | 0.019 | 0.030 |
| G3 "documented kin" rule | 21 | 6.00 | 6.25 ± 0.49 | -0.51 | 0.323 | 0.00 (0.008) | 0.657 | 0.301 |
| G4 partner named in the entry | 45 | 6.56 | 6.22 ± 0.31 | 1.06 | 0.866 | 0.00 (0.009) | 0.786 | 0.888 |
| G4b seals on the same-day deed | 17 | 6.94 | 6.18 ± 0.56 | 1.35 | 0.918 | 0.00 (0.010) | 0.745 | 0.776 |

- **G1 is the reference.** A person's own seals resemble each other (they were often re-cut, or are a seal compared with a tomb or portrait version), and the test sees it.
- **G3 is not a clean kin set.** The preregistered "documented kin" rule (a kin word within 80 characters of the other owner's surname) picks almost the same pairs as G2 (21 pairs, nearly all of them G2 pairs; G2 has 39). It is reported as preregistered but adds little.
- **The two same-surname pairs at distance 1:**
  - Bird: 436 (1484) and 359 (1573). The later mark has one more initial.
  - Thorne: Robert Thorne the elder's mark (265, 1489: streamer, bar, loop, initial, W base) and Nicholas Thorne's (303, 1561), which is the same without the streamer. Nicholas Thorne's other mark (476, from a portrait of 1530) is 303 plus a triangle. Hudd does not say that Nicholas was Robert's son; Bristol histories do, but this was not checked here.
- This is the one family in the sample that looks like Homeyer's "a stroke more or less", and the change is a **removed** streamer, not an added bar.

### B3 generations

| Family set | ordered pairs (≥ 10 years apart) | mean bar change (later minus earlier) | era null (same 50-year bin): mean ± sd, p | order null p | share where later ⊇ earlier (null) |
|---|---|---|---|---|---|
| G2 same surname, different persons | 36 | 0.14 | 0.15 ± 0.27, p 1.000 | 0.627 | 0.028 (0.019) |
| G3 "documented kin" rule | 22 | 0.09 | 0.15 ± 0.35, p 0.895 | 0.856 | 0.000 (0.020) |

### B4 office

Marks with an extracted owner: 305 (108 office holders). The null permutes the office label within 50-year bins (10,000 times).

| Feature | office holders | others | difference | z | p |
|---|---|---|---|---|---|
| bars | 0.73 | 0.82 | -0.09 | -1.03 | 0.320 |
| parts | 3.75 | 3.90 | -0.15 | -0.90 | 0.373 |
| four | 0.07 | 0.04 | 0.03 | 0.86 | 0.436 |
| cross_top | 0.23 | 0.24 | -0.01 | 0.31 | 0.778 |
| orb | 0.32 | 0.36 | -0.04 | 0.10 | 1.000 |
| initials | 0.44 | 0.35 | 0.10 | 1.39 | 0.191 |
| shield | 0.25 | 0.22 | 0.03 | 1.08 | 0.290 |

Hand check of 30 random entries: no false office flag. 3 office holders were missed because no owner was extracted for them (Elyott 291, Haviland 367, Crumpe 395). Because every miss was an owner-less mark, B4 is run over marks with an extracted owner only (a deviation, listed below).

### Controls

| Control | replicates × permutations | B2 detected p < 0.01 | B3 detected p < 0.01 | B2 p < 0.05 | B3 p < 0.05 |
|---|---|---|---|---|---|
| positive: each later family member = previous + one straight bar | 200 × 2000 | 1.00 | 0.99 | 1.00 | 1.00 |
| positive (power only): previous ± one random part | 200 × 2000 | 1.00 | 0.00 | 1.00 | 0.01 |
| negative: owners shuffled within 50-year bins (false-positive rate) | 200 × 2000 | 0.03 | 0.00 | 0.10 | 0.05 |

- **Add-a-bar positive control.** Detected in 99-100% of simulations by both tests, so the family-size structure is enough to see a "son adds a bar" practice.
- **± one random part.** Seen by B2 in every simulation, and never by B3. That is expected: random additions and removals do not change the bar count on average.
- **Shuffled owners.** False-positive rate 10% for B2 and 5% for B3 at p < 0.05. B2 runs about twice the nominal rate, so the G2 surname p of 0.029 is not distinguishable from what shuffled owners give.

## C. Voynich parallel (descriptive; no meaning, no derivation)

Corpus 10b `voynich_running`, counted on tokens.

| Series | counts |
|---|---|
| gallows k / t / f / p | 9,221 / 4,242 / 183 / 600 (one loop k+f 66%, left bar f+p 5.5%) |
| benched ckh / cth / cfh / cph | 864 / 887 / 66 / 198 (12% of all gallows) |
| ch / sh | 8,015 / 4,265 (sh 35%) |
| i-run length 1 / 2 / 3 / 4 | 2,423 / 4,080 / 173 / 1 (followed by n 5,710, r 649) |
| e-run length 1 / 2 / 3 / 4 | 9,182 / 3,956 / 349 / 6 |
| marks, bars per dated mark 0 / 1 / 2 / 3 / 4 (all 434) | see B1 |

**One-stroke minimal pairs.** The statistic is the share of word types (frequency ≥ 2) that have another attested type one step away. The own null is 30 random sets of the same number of unit-pair substitutions, drawn from the corpus's 20 most frequent units.

| Corpus | rule set | share of types | share of tokens | own null mean ± sd | z | z, substitutions only | substituted position (initial / medial / final) |
|---|---|---|---|---|---|---|---|
| voynich_running | k-t, f-p, k-f, t-p, ch-sh, ckh-cth, cfh-cph, ckh-cfh, cth-cph, i run +-1, e run +-1 | 0.691 | 0.759 | 0.430 ± 0.106 | 2.46 | 2.44 | 675 / 1869 / 44 |
| latin_bede | n-m, c-e, l-t, i-l | 0.014 | 0.043 | 0.012 ± 0.010 | 0.22 | -0.00 | 17 / 24 / 10 |
| italian_dante | n-m, c-e, l-t, i-l | 0.055 | 0.236 | 0.044 ± 0.031 | 0.34 | -0.12 | 48 / 53 / 39 |
| encrypted_bede | b-h, z-x, a-q, k-a | 0.014 | 0.043 | 0.012 ± 0.010 | 0.22 | -0.00 | 17 / 24 / 10 |
| timm_fake | k-t, f-p, k-f, t-p, ch-sh, ckh-cth, cfh-cph, ckh-cfh, cth-cph, i run +-1, e run +-1 | 0.136 | 0.258 | 0.240 ± 0.033 | -3.11 | -2.57 | 279 / 282 / 233 |
| voynich_shuffled_within_page | k-t, f-p, k-f, t-p, ch-sh, ckh-cth, cfh-cph, ckh-cfh, cth-cph, i run +-1, e run +-1 | 0.691 | 0.759 | 0.430 ± 0.106 | 2.46 | 2.44 | 675 / 1869 / 44 |
| latin_bede_planted_n_to_m | n-m, c-e, l-t, i-l | 0.213 | 0.167 | 0.018 ± 0.036 | 5.35 | 4.80 | 62 / 711 / 17 |

- Encrypted Bede equals Bede, and the shuffled Voynich equals the Voynich, by construction: a substitution maps the rule set onto itself, and a word shuffle keeps the types.
- The planted control (an n-to-m variant added for 20% of Bede's types) is detected (z 5.35).
- In the Voynich the substituted glyph is medial in 72% of hits and final in 2%: gallows and benches are rarely word-final.

**Marks, for comparison.** 56% of the 434 dated marks have another mark one part away (618 pairs of 93961). The differing part: init 118, pict 66, xf 59, lp 50, heart 44, star 40, sh 31, ct 30, bc 26, tri 25. Height of the differing part: - 424, T 71, F 55, M 41, U 33 (- = staff-less mark or initial).

**What is parallel.** Both systems are built from a small set of base forms that occur with one stroke more or less: bars, loops and initials in marks; loops, a left bar, a plume, and minim and e counts in the Voynich. In both, a large share of the inventory has a neighbour one step away.

**What is not parallel.** Mark variants mostly differ by a whole added figure (an initial, a picture, a free cross). Voynich variants differ by a stroke inside a glyph, inside a word. Nothing here is evidence that Voynich glyphs derive from marks, or the reverse.

## Sub-test B: curled crossbars vs `lig_ch` (preregistered separately, PR #256)

**Parts.** Every bh and bc token (the curled family) and every bs token (straight) of the 434 dated marks, cropped automatically by the preregistered band rule. That gives 231 parts: 27 bh, 33 bc and 171 bs. 16 tokens had no matching horizontal run. The automatic crop of 139's bar overlaps the hand crop of PR #254 with an intersection over union of 0.71. The crops are in `results57/curled_bar_crops.png`.

**Metric.** The round-45 metric (as in `tools/glyphs/pair_hudd.py`), 8 orientations, 830 null letters.

| Version | run | n curled / straight | (a) median D curled vs straight, diff, z, p | (b) mean share of same-cell null letters at least as close (0.5 = chance), z, p |
|---|---|---|---|---|
| clean | lig_ch | 60 / 171 | 0.707 vs 0.894, -0.186, z -4.93, p < 0.0001 | 0.397, z -2.90, p 0.0016 |
| clean | lig_ch, without Hudd 139 | 59 / 171 | 0.701 vs 0.894, -0.193, z -5.02, p < 0.0001 | 0.390, z -3.09, p 0.0010 |
| clean | positive control: + 10 warped lig_ch | 70 / 171 | 0.691 vs 0.894, -0.203, z -5.70, p < 0.0001 | 0.343, z -4.71, p < 0.0001 |
| clean | negative: query null:syriac:0x71f | 60 / 171 | diff -0.051, z -1.57, p 0.062 | 0.722, z 5.71, p 1.000 |
| clean | negative: query null:gurmukhi:0xa32 | 60 / 171 | diff -0.014, z -0.26, p 0.398 | 0.669, z 4.39, p 1.000 |
| clean | negative: query null:gurmukhi:0xa25 | 60 / 171 | diff -0.048, z -0.75, p 0.250 | 0.729, z 5.96, p 1.000 |
| clean | negative: query null:syriac:0x71e | 60 / 171 | diff 0.086, z 1.68, p 0.952 | 0.643, z 3.73, p 1.000 |
| clean | negative: query null:ethiopic:0x1206 | 60 / 171 | diff -0.118, z -2.68, p 0.0027 | 0.778, z 7.33, p 1.000 |
| clean | Hudd 139 bar (automatic crop) | | D 1.054: rank 50 of 60 curled, 180 of 231 bars | 0.665 of all null letters at least as close |
| fast_hand | lig_ch | 60 / 171 | 0.669 vs 0.780, -0.111, z -2.68, p 0.0018 | 0.453, z -1.37, p 0.084 |
| fast_hand | lig_ch, without Hudd 139 | 59 / 171 | 0.673 vs 0.780, -0.106, z -2.57, p 0.0024 | 0.455, z -1.32, p 0.094 |
| fast_hand | positive control: + 10 warped lig_ch | 70 / 171 | 0.592 vs 0.780, -0.188, z -4.65, p < 0.0001 | 0.389, z -3.30, p 0.0003 |
| fast_hand | negative: query null:syriac:0x71f | 60 / 171 | diff -0.103, z -2.57, p 0.0029 | 0.751, z 6.68, p 1.000 |
| fast_hand | negative: query null:gurmukhi:0xa32 | 60 / 171 | diff -0.054, z -1.28, p 0.085 | 0.722, z 5.89, p 1.000 |
| fast_hand | negative: query null:gurmukhi:0xa25 | 60 / 171 | diff -0.037, z -0.75, p 0.187 | 0.757, z 6.66, p 1.000 |
| fast_hand | negative: query null:syriac:0x71e | 60 / 171 | diff -0.004, z -0.08, p 0.458 | 0.746, z 6.54, p 1.000 |
| fast_hand | negative: query null:ethiopic:0x1206 | 60 / 171 | diff -0.065, z -1.46, p 0.067 | 0.788, z 7.69, p 1.000 |
| fast_hand | Hudd 139 bar (automatic crop) | | D 0.518: rank 14 of 60 curled, 27 of 231 bars | 0.081 of all null letters at least as close |

Holm over the four tests: clean (a) 0.0004, clean (b) 0.0048, fast-hand (a) 0.0048, fast-hand (b) 0.084.

Closest parts to `lig_ch`: clean 461 bc:FC, 194 bc:FC, 292 bs:MC, 157 bc:FC, 272 bs:FC, 393 bs:FC, 57 bc:UR, 106 bs:TC; fast-hand 461 bc:FC, 194 bc:FC, 104 bc:TC, 355 bs:MR, 106 bs:TC, 157 bc:FC, 272 bs:FC, 292 bs:MC.

**Reading.**
- Test (a) is significant in both versions, and the planted copies are found.
- But a curved bar is closer than a straight bar to some curved letters too (the negative queries above), so (a) mixes "`lig_ch`-like" with "curved".
- For `lig_ch` the clean (a) effect (z -4.9) is larger than for any of the five random letters (strongest -2.7). In the fast-hand version it is not (-2.7 vs -2.6).
- Test (b) is significant only in the clean version. The negative queries cannot calibrate (b): a letter used as the query is always closer to other letters than to bar crops, so their (b) scores sit near 1.
- Hudd 139's automatic crop is not among the closest curled bars.
- **Verdict:** weak support that curled crossbars, as a class, look more like `lig_ch` than straight crossbars do. No support for 139 in particular.

## Deviations from the preregistrations

- **Group entries.** Marks in multi-mark group entries (409-424, Roger Palmer's bale marks; 370-372) share one text, so they get no owner. Otherwise they would have made one 15-mark "person".
- **Owner names.** For an inscription of the form "X Y DE Z", the surname is Y, not the place name Z (e.g. GRATELE DE ANDOVERE). Final -e, -i and -ey spellings are trimmed together. Both rules were fixed after listing the extracted owners and before any statistic.
- **B4.** Restricted to marks with an extracted owner (see the hand check).
- **Part C own null.** As preregistered, the random set has as many rules as the Voynich set (11: 9 substitutions plus two run rules). A substitutions-only comparison (9 random pairs) is added.
- **Minimal-pair height table.** In `family_tests.json` this was fixed before the final run: init tokens carry a letter, not a height. The full script was rerun with fixed seeds, so the B1-B4 numbers did not change.

## Limits

- One labeller, who knew the bars question. The 43 new labels are blind to owner and date only.
- Owners and kin come from OCR text and Hudd's wording. A shared surname is weak evidence of kinship, and the stricter kin rule did not isolate real kin. 36 ordered family pairs is a small sample; the positive control states what it can and cannot see.
- Years are the dates of deeds or seals, not the date a mark was designed.
- Hudd's drawings are redrawn from seals, tombs and portraits.
- The literature search could not reach Girling or Elmhirst, the two main English surveys. An English period source on what the parts meant may exist and was not seen.
- Part C and sub-test B are shape statistics. They say nothing about what a mark part or a Voynich glyph meant.
