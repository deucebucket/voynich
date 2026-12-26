> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 100: does a consistent modification grammar map a source sign set onto the Voynich glyphs? (issues #123, #181, #183)

## Verdict

**Preregistered verdict: null.** No source set beats null.

None of the 11 primary sets has both a Holm-adjusted pooled p < 0.05 and a gain above every coherent null script. Gothic textura passes the Holm p (0.011) but ranks 2nd of 35, behind Thaana.

The grammars the fit picks are almost all "identity only". When a source set fits, it fits through unedited look-alikes, not through a few reused edits.

The dated sets do not beat null either:
- pre-1450 alchemical signs;
- pre-1450 merchant marks;
- the papal-curia cipher signs (Lavinde 1379, Petrus 1363);
- the Prague bastarda of 1401-1404;
- the verified Cappelli signs.

**The gates did not fully pass. The readouts are weak in both directions.**
- **PC1** (synthetic cipher alphabets) found the right source for 5 of 5 seeds: p 0.001, 1st among the coherent scripts. It did not recover the grammar: mean full recall 0.07, against a gate of 0.5.
- **PC2** (Cherokee vs Latin capitals) missed its gate narrowly. Latin capitals reached p 0.001 but ranked 2nd of 34 coherent scripts, behind Meetei Mayek (450.7 vs 450.1 bits).
- So the method detects a source alphabet, but with this distance, pen and vocabulary it cannot see an edit grammar. Under the prereg, the Voynich readouts are reported but cannot count as evidence *against* a derivation by edits.

**Caveat on the pooled null.** Calibration shows the pooled pseudo-script null is anti-conservative: 6 of the 36 null scripts reach p < 0.05 against it. A pooled p alone therefore means "fits better than random matched letters", not "beats null". The coherent-script criterion is the binding one.

**Exploratory results:**
- **Named pairs.** Of the project owner's named pairs, only "Pi2" (Lavinde key 13 z, flipped vertically, vs the f1r red V) stands out: raw p 0.008, rank 4 of 332 cipher signs, 9.5th percentile of random pairs. Holm over the 7 named tests gives 0.056. The pairs were picked by eye, which biases every p downward.
- **Global flip.** No set shows a single "written upside down" orientation beyond what the null scripts show. Free per-pair flipping is worth about 24 bits to any random script.
- **Date gradient.** Every dated tier fits the Voynich glyphs at or below the null. The tier ordering repeats for Latin and for five null scripts, so it belongs to the sign sets, not to the Voynich.
- **X / saltire.** Common in Hudd's marks (22%); more often hidden in shields before 1450, more often on the staff foot after. Rare in the Voynich (EVA x: 41 glyph tokens in ZL).

Shapes only. Every pairing shown is a **shape derivation candidate, not a reading**. No sound or meaning is given to any glyph. The plaintext letters of the cipher signs and the glosses of the Cappelli signs imply nothing about Voynich glyphs.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Method

- **Preregistration and addenda.** The prereg is `scripts100/PREREG100_DERIVED_SCRIPT.md`, PR #386, merged before any number. Each dated exploratory addendum was committed before its own numbers:
  - `PREREG100_ADDENDUM_LAVINDE.md`: cipher sets, named pairs, Cappelli, bastarda.
  - `PREREG100_ADDENDUM_DATE_GRADIENT.md`.
  - `PREREG100_ADDENDUM_GLOBAL_FLIP.md`.
- **Representation.** Every glyph becomes a stroke skeleton (Zhang-Suen, spur prune, branch graph; `lib100d.py`) and is redrawn with one uniform pen.
- **Edit vocabulary (115 rules).**
  - 8 orientations (the dihedral group) x 14 modifications: none, drop short/long branch, add loop/bar/plume/tail, add **fork (Y part)**, add **cross (X part)**, close/open bowl, straighten, curl, fast-cursive simplify.
  - 3 merges: two signs side by side, sign + Y part, sign + X part.
- **Distance.** The round-45 shape + structure distance D, measured after each edit. D = 1 is a typical random pair.
- **MDL objective.**
  - Each grammar rule costs 9.8 bits.
  - An explained glyph costs log2 k + log2 |G| + 20 D bits.
  - An unexplained glyph costs log2 k + 20.
  - Each source sign may serve at most 2 glyphs (Hungarian assignment). The grammar is searched greedily.
  - Gain = bits saved against coding the 27 v2 core masters from scratch.
- **Nulls.**
  - Pooled complexity-matched pseudo-scripts, B = 1,000.
  - Coherent null scripts: the gain must beat every one of 36 (deviation 1).
  - 5 scrambled-Voynich inventories (branches cut, rotated and shifted), reported.
- **Subsets.** k = min(|S|, 24), with R = 20 subsets for larger sets.
- **Files.**
  - Scripts: `scripts100/1050`-`1062` and `lib100d.py`.
  - Results: `results100/derived/`. All tables are in `results100/derived/tables.md`.
  - Figure: `results100/pairings.png`.
  - Distance caches (`results100/derived/cache/`, about 300 MB) are not committed. They rebuild with 1051 -> 1052 -> 1053 (and 1059/1060 dist steps for the addenda).

## Controls

| control | result | gate |
|---|---|---|
| PC1 synthetic cipher alphabets: Noto Sans a-z, 3 random rules, warp + pen; source Latin in Liberation Serif; 5 seeds | Source recovered 5/5 (p 0.001, z 7.4-18.9, 1st of 35 coherent). Grammar recovered 0/5: full recall 0.07, modification recall 0.07 | source: pass; grammar: **fail** |
| PC2 Cherokee (40) vs Latin capitals | gain 450.1 vs null 384.9, z 12.2, p 0.001, but 2nd of 34 (Meetei Mayek 450.7) | **fail (narrow)** |
| PC2 Cherokee vs Greek capitals (reported) | p 0.033, 3rd of 34 | - |
| PC3 Glagolitic vs Greek minuscule | not run: no Glagolitic font on this machine | - |
| Negatives: Latin a-z vs Ethiopic / Thai / Tamil / Georgian / Armenian | p 0.13 / 1.0 / 0.99 / **0.005** / 0.56; Georgian is a pooled-p false positive (5th of 34 coherent) | 1 of 5 |
| Calibration: each null script as source vs Voynich, against the rest of the pool | 6 of 36 at p < 0.05 (lowest: Ethiopic, Sinhala, Gujarati, Meetei 0.005) | the pooled null is anti-conservative (about 3x); the coherent criterion is needed |

## Source sets vs Voynich (lambda 20)

**Positive excess (gain above the null mean) means the set describes the Voynich inventory better than random matched letters.** "Coherent rank" places the set among the 36 null scripts plus itself.

| set | family | date of forms | gain | null mean (sd) | z | p | Holm p | coherent rank | grammar used (pairs) |
|---|---|---|---|---|---|---|---|---|---|
| goth_tex | primary | modern faces after 15th-c. models | 246.6 | 239.9 (2.0) | 3.36 | 0.001 | 0.011 | 2/35 | id x26 |
| goth_frak | primary | modern faces | 233.7 | 242.1 (2.0) | -4.27 | 1.0 | 1.0 | 11/35 | id x25 |
| cappelli | primary | drawn 1901 after 14th-15th c. MSS | 208.0 | 240.7 (2.0) | -16.2 | 1.0 | 1.0 | 29/35 | rot180+drop_long x17, id x9 |
| alch_pre | primary | **pre-1450** (Marc. gr. 299) | 225.8 | 240.4 (2.3) | -6.37 | 1.0 | 1.0 | 18/35 | id x15, transpose+drop_long x12 |
| alch_later | primary | **later** (1478) | 192.8 | 228.1 (11.9) | -2.96 | 0.99 | 1.0 | 27/37 | transpose+straighten x11, rot270+add_fork x8, id x6 |
| alch_uni | primary | **post-period form (1620-1720 tables)** | 196.5 | 225.1 (3.0) | -9.66 | 1.0 | 1.0 | 28/35 | antitranspose+add_tail x17, id x10 |
| planet_apoth | primary | Unicode, modern renderings | 221.2 | 222.5 (2.9) | -0.46 | 0.68 | 1.0 | 15/35 | mirLR+drop_long x21, id x6 |
| latin_min | primary | modern font | 238.1 | 235.6 (2.4) | 1.03 | 0.15 | 1.0 | 8/35 | id x27 |
| roman_num | primary | mixed | 238.1 | 242.8 (10.5) | -0.45 | 0.69 | 1.0 | 7/35 | id x26 |
| marks_pre | primary | **pre-1450** (Hudd) | 61.4 | 166.0 (4.2) | -25.0 | 1.0 | 1.0 | 35/35 | merge_Y x9, rot180+drop_long x9 |
| marks_later | primary | **later** (Hudd) | 68.1 | 187.3 (3.9) | -30.7 | 1.0 | 1.0 | 35/35 | merge_Y x14, id x7 |
| masons_pre | secondary | pre-1450 (Rziha) | 228.7 | 238.0 (2.6) | -3.61 | 1.0 | - | 14/35 | id x27 |
| masons_later | secondary | later | 192.4 | 232.2 (2.7) | -14.9 | 1.0 | - | 30/35 | rot180+simplify x21 |
| runes | secondary | Unicode | 229.9 | 242.1 (2.0) | -6.04 | 1.0 | - | 15/35 | id x14, merge_Y x13 |
| latin_cap | secondary | modern font | 255.8 | 232.1 (2.6) | 9.23 | 0.001 | - | **1/35** | id x27 |
| greek_min | secondary | modern font | 226.4 | 239.9 (10.3) | -1.31 | 0.90 | - | 16/35 | merge_Y x14, id x13 |
| greek_cap | secondary | modern font | 228.2 | 223.8 (13.0) | 0.33 | 0.38 | - | 11/35 | mirLR+drop_long x19 |
| cipher_pre1450 | addendum | **pre-1450** (1363-1379, Meister 1906) | 239.7 | 240.4 (2.2) | -0.34 | 0.64 | - | 6/35 | id x26 |
| lavinde_k03 | addendum | **pre-1450** (1379) | 240.9 | 243.4 (2.1) | -1.19 | 0.89 | - | 5/35 | id x16, merge_Y x11 |
| bastarda_ljs174 | addendum | **pre-1450** (Prague 1401-1404) | 234.2 | 238.0 | -1.95 | 0.97 | - | 10/35 | id x27 |
| cappelli_verified | addendum | glosses verified (data101) | 198.5 | 239.7 (2.1) | -20.0 | 1.0 | - | 31/35 | rot180+drop_long x19, id x6 |

**Readout.**
- **Gothic textura** fits better than random letters but not better than Thaana.
- **Latin capitals** (secondary) beat every coherent script. They do it through unedited look-alikes (S-l, O-o, C-c, P-f), not through a grammar. Generic round and straight shapes fit many scripts; see the Georgian false positive and the calibration.
- **Every dated pre-1450 set** fits at or below null. That includes the Lavinde/cipher sets (6th and 5th of 35) and the bastarda (10th of 35).
- **Marks** are whole composite figures and fit far worse than letters.
- **Scrambled Voynich** (same strokes, configuration destroyed) gives every set about half the gain (e.g. goth_tex 133 vs 247). The fit does see configuration.
- **Sensitivity (lambda 10/40)** keeps the ordering. Only goth_tex and latin_cap stay at p <= 0.005 throughout; lavinde_k03 reaches p 0.015 at lambda 40.

**Best pairs of the dated sets** (D after the rule; all under the identity rule unless stated):
- cipher_pre1450: f = Lavinde k14 null "4" (0.26); p = Petrus p99 o (0.32); x = Lavinde k12 r (0.32); l = k14 null (0.34).
- lavinde_k03: q = k03 n (0.20); d = k03 m (0.32); r and s = k03 q (0.33).
- bastarda_ljs174: **EVA d = bastarda round s** (s_round_3, 0.24) is the best pair of the set. This fits the note that round d and round s are both 8-like in this hand. Then e = c (0.30), c = c (0.34), g = f (0.36).
- alch_pre: l = Venus sign (0.22); f = "assay" (0.29); e, s and o via transpose + drop_long.

## Named pairs (dated exploratory)

How the columns are computed:
- **D:** min over the 112 variant rules.
- **null p:** one-sided (smaller D = closer), against 200 null letters of the same complexity decile under the same freedom. p = (1 + #null <= obs) / 201.
- **rank:** among the 332 cipher signs (Cappelli rows: among the 40 verified Cappelli signs).
- **random %:** share of 200 random (cipher sign, v2 core master) pairs that are closer than this pair under the same freedom.
- **Holm:** over the 7 named tests.

| pair | identity D | The project owner's flip D | best rule (D) | null p | Holm p | rank | random % |
|---|---|---|---|---|---|---|---|
| L1 Lavinde k03 y (stem on a double loop) vs the project owner's crop | 0.63 | - | rot180 + add_loop (0.48) | 0.017 | 0.10 | 123/332 | 27.5 |
| L2 k04 n vs @176 ("R type") | 0.53 | rot180 0.56 | mirLR + add_cross (0.44) | 0.22 | 0.87 | 149/332 | 20.0 |
| **L3 k13 z vs f1r red V (f1r_04, "Pi2")** | 0.98 | **mirTB 0.93** | **mirTB + add_plume (0.35)** | **0.008** | **0.056** | **4/332** | **9.5** |
| L4 k03 f vs v3 Hand-3 x ("Y?") | 0.69 | mirTB 0.53 | mirTB + add_cross (0.45) | 0.35 | 1.0 | 66/332 | 24.0 |
| C1 Cappelli pXXXI_04 "= esse" vs sh | 1.46 | - | antitranspose + drop_long (1.15) | 0.97 | 1.0 | 38/40 | 90.0 |
| C1 vs ch | 2.28 | - | rot270 + drop_long (1.72) | 1.0 | 1.0 | 39/40 | 99.5 |
| C1 vs e+e | 2.06 | - | rot90 + drop_long (1.43) | 0.99 | 1.0 | 39/40 | 97.5 |

- **Eye-selection caveat.** the project owner chose all of these by eye from many Symbol Lab tiles, so even the raw p values are optimistic. No named pair survives Holm.
- **L3.** A pi shape turned upside down, with its arms curled, is the 4th-closest of 332 cipher signs to the f1r red mark. Context only: the f1r red marks sit at paragraph starts on f1r, the page where Fagin Davis's 2024 MSI shows erased marginal letter columns (`ledger/msi_2014.md`).
- **L1.** The folio of the project owner's crop was not identified. The search covered all v2 @-code masters (the nearest is @188 on f114r.1, which it is not) and the data56 object crops. His crop itself is the query.
- **Cappelli "esse".** This distance cannot score it fairly: the sign is four separate pieces, and the structure term penalizes the component count. The parallel "base + stroke above = marked form" mapped to "ch + plume = sh" is therefore not tested by shape.
- **sh vs ch, structural check** (exploratory, `1062_sh_ch.py`, corpus 10b; null = 156 random glyph pairs within 4x of their frequencies):
  - Word-initial rate: sh is not more often initial than ch (+0.015; 47% of random pairs are as high).
  - Following length: sh is not followed by shorter remainders (-0.08; 49% as low).
  - Twins: 40% of sh-word types have an attested ch-twin, which only 1.3% of random pairs reach. The reverse direction is also high (25%).
  - So sh and ch are interchangeable in the same word frames. That is consistent with a marked/unmarked pair, but it does not show the direction of an abbreviation.

## Global flip test (dated exploratory)

Each set is fitted with ONE orientation applied to all its signs (modifications free within it, no merges), and once with a per-pair free choice among the four orientations.
- Cells show excess bits over the pooled null (B = 200), with p in brackets.
- **Spread:** best minus runner-up global orientation, with its p against the pseudo-scripts and its rank among the coherent scripts.
- **Inflation:** free-flip gain minus identity gain, for the set and for the null.

| set | id | vertical flip | horizontal flip | 180 | free flip | best (spread, p, coherent rank) | inflation set / null |
|---|---|---|---|---|---|---|---|
| lavinde_k03 | -6.7 (1.0) | -3.8 (0.95) | +1.6 (0.26) | -1.0 (0.69) | -7.3 (1.0) | mirLR (4.0, 0.04, 18/35) | 22.8 / 23.4 |
| cipher_pre1450 | -6.2 (1.0) | -12.2 (1.0) | -16.1 (1.0) | -19.5 (1.0) | -18.4 (1.0) | id (8.6, 0.005, 5/35) | 11.8 / 24.0 |
| bastarda_ljs174 | +0.2 (0.47) | -3.0 (0.91) | -8.1 (1.0) | -0.6 (0.65) | -4.3 (0.98) | id (4.1, 0.03, 17/35) | 20.3 / 24.8 |
| latin_min | +5.3 (0.03) | +20.4 (0.005) | +9.1 (0.005) | +18.4 (0.005) | +6.4 (0.005) | mirTB (3.6, 0.005, 17/35) | 26.1 / 25.1 |
| latin_cap | +27.9 | +30.7 | +38.5 | +39.2 | +31.4 | rot180 (0.7, 0.62, 30/35) | 28.3 / 24.8 |
| goth_tex | +6.2 | +12.2 | +9.7 | +16.4 | +6.3 | rot180 (2.7, 0.08, 18/35) | 24.9 / 24.8 |
| alch_pre | -18.6 | -19.9 | -18.5 | -12.5 | -16.4 | rot180 (3.1, 0.06, 18/35) | 26.0 / 23.8 |
| alch_uni (post-period form) | -30.8 | -23.3 | -23.6 | -31.7 | -27.5 | mirTB (1.2, 0.43, 27/35) | 28.1 / 24.8 |
| planet_apoth | -0.7 | -3.7 | +4.8 | -7.4 | +3.6 | mirLR (4.5, 0.02, 13/35) | 28.5 / 24.2 |
| marks_pre | -88.4 | -85.9 | -85.9 | -81.5 | -93.7 | rot180 (5.8, 0.005, 10/35) | 17.3 / 22.6 |

All 20 sets are in `results100/derived/global_flip.json`.

**Readout.**
- **Free per-pair flipping is worth about 24 bits (about 1 bit per glyph) to a random script,** and every set gains about the same. Flipped by-eye matches are expected by chance.
- No set's best global orientation stands out against the coherent scripts. The highest is 5th of 35, for cipher_pre1450, and that orientation is the identity.
- Across the coherent null scripts, the best orientation is spread over all four (for the Lavinde comparison: id 15, vertical 2, horizontal 8, 180 9).
- Nothing favours "written upside down".

## Gallows / k family (dated exploratory)

Two statistics on the 8 gallows targets (k t p f cth ckh cph cfh), each against 1,000 pooled pseudo-scripts: the mean best D, and the gallows-minus-rest contrast.

| set | gallows mean D | null mean D | p (gallows closer) | contrast p |
|---|---|---|---|---|
| cipher_pre1450 | 0.333 | 0.312 | 1.0 (worse than null) | 0.43 |
| lavinde_k03 | 0.326 | 0.311 | 0.995 | 0.026 (the rest fits even worse) |

The Lavinde signs do not map onto the gallows / k family better than random letters, and their best matches do not cluster on gallows. The sets whose gallows fit beats null are goth_tex, goth_frak, alch_pre and latin_min (p 0.001).

## Date gradient (dated exploratory)

The derived-script fit is run separately for dated tiers of the same sign families. Cells show excess gain over the pooled null (B = 200), with a 95% CI by target bootstrap (Voynich and Latin targets) and z.

| target | a Greek 975-1025 (n 40) | a2 Greek 1478 (n 22) | b astro ca. 1400-1420 (n 12) | c astro 1450-1550 (n 40) | b2 bastarda letters 1401-04 (n 38) | d Unicode 1620-1720, post-period form (n 40) |
|---|---|---|---|---|---|---|
| **Voynich** | -31.6 [-65.5, -7.9] | -36.1 [-81.4, -19.1] | -7.1 [-23.0, 4.2] | -40.1 [-61.5, -12.5] | -3.7 [-21.8, 18.5] | -21.5 [-37.7, -6.4] |
| Latin a-z | -78.2 [-99.3, -53.2] | -65.2 [-104.8, -38.5] | -30.8 [-42.6, -10.1] | -68.4 [-84.6, -46.9] | -11.5 [-36.0, 5.7] | -26.7 [-36.2, -11.1] |
| Cherokee | -96.5 | -161.1 | -26.0 | -52.0 | +38.7 | -46.4 |
| Ethiopic | -77.2 | -153.9 | +4.1 | -39.5 | +22.2 | -32.3 |
| Thai | -165.5 | -160.3 | -35.2 | -110.7 | -45.0 | -56.1 |
| Tamil | -29.3 | -35.5 | -19.1 | -34.0 | +18.6 | -25.6 |
| Georgian | -86.0 | -83.6 | -19.4 | -56.0 | +13.0 | -30.0 |
| Armenian | -136.5 | -150.4 | -36.7 | -108.5 | -55.8 | -47.9 |

Sources: tier a is `data101/greek_alchemical_signs`; tier b is LJS 226; tier c is mostly LJS 215 (1511).

**Readout.** The Voynich fit is **neither flat nor rising toward the later forms**. Every sign tier sits below null:
- **closest to null:** the small c. 1400-1420 astro tier (CI includes 0);
- **intermediate:** the Unicode tables;
- **lowest:** the 1511 astro tier and both Greek tiers.

The **same ordering appears for Latin and for all five null-script targets**. The b tier is the least negative everywhere, and Greek and the 1511 tier are the most negative. So the pattern is a property of the sign sets (size, stroke style), not of the Voynich glyphs.

The bastarda letters fit Cherokee, Ethiopic, Tamil and Georgian above null but the Voynich only at null (-3.7, CI includes 0). This is not read as a date. Post-period forms were kept and tested, as the project owner asked; they do not fit better than the period forms.

## X / saltire and Y / fork (exploratory)

the project owner: [project hypothesis, see Research Questions in the ledger]

**8a. Labels.** A first pass labelled all 1,624 marks by eye from contact sheets showing ids only (no dates). A blind second pass covered a seeded 20% (325 marks).

| corpus, period | n | X yes (share) | X kind: on staff / free / crossed staffs | X hidden in a shield or crest | Y yes (share) |
|---|---|---|---|---|---|
| Hudd pre-1450 | 241 | 43 (17.8%) | 11 / 27 / 5 | 19 of 43 | 5 (2.1%) |
| Hudd >= 1450 | 193 | 50 (25.9%) | 35 / 12 / 3 | 3 of 50 | 21 (10.9%) |
| Hudd undated | 54 | 13 | 10 / 3 / 0 | 2 | 0 |
| Rziha pre-1450 (Romanesque etc.) | 169 | 19 (11.2%) | 2 / 16 / 1 | 1 | 7 (4.1%) |
| Rziha later (Renaissance) | 50 | 11 (22%) | 9 / 2 / 0 | 0 | 5 (10%) |
| Rziha Gothic (undated) | 917 | 111 (12.1%), plus 112 unclear | 46 / 51 / 14 | 2 | 177 (19.3%) |

- **Position of the X on the staff (Hudd):** before 1450 it is mostly off the staff (30 of 43); after 1450 mostly at the foot (30 of 50).
- **Pre vs later, Fisher test:** Hudd X p 0.046; Hudd Y p 0.0001; Rziha X p 0.06; Rziha Y p 0.15.
- **The project owner's hypothesis on X in crests ([project hypothesis, see Research Questions in the ledger]).** It fits the pre-1450 X: 19 of 43 sit inside shields, against 3 of 50 later. The later X is a standalone mark at the staff foot. The forked staff (Y) is mostly a post-1450 feature.
- **Blind agreement:** X raw 0.92, kappa 0.70 (yes vs rest; 3-way kappa 0.59). Y raw 0.96, kappa 0.79.
- **Caveats:** pass 1 counted asterisks and chi-like marks as X (they can be split out by the notes "asterisk" / "chi"). 131 Rziha cases of a staff crossed by an oblique stroke are "unclear".
- **Mechanical skeleton detector** (4 diagonal arms = saltire, 3 arms = fork): its agreement with the eye is poor (kappa 0.05-0.38), so it is not used for any claim.

**8b. Literature** (`results100/derived/literature_notes.md`). Period evidence is kept apart from later readings.

*Period evidence:*
- Homeyer 1870 cites a 961 charter whose signum combines a plain cross with an Andreaskreuz (pl. XXXI.48).
- He also cites a 16th-c. incendiary's sign: a staff topped by a saltire (pl. XXX.11).
- No dated seal or statute naming a saltire as a merchant's mark was found.
- Hudd 1911 never writes "saltire", "St Andrew", "rune" or "fork". His only X remark is hearsay: the X on beer barrels is "said by some" to be a relic of marks with an "X" or cross "for luck, or to keep the devil out".

*Later readings:*
- Homeyer reports the rune-origin claim and limits it: "die Runenform hat einzelnen Hausmarken zu einem Vorbilde gedient; viel haeufiger aber ist die Einerleiheit der Gestalten eine absichtslose".
- He derives forked forms mostly from tools and animal tracks (Gabel, Wolfsangel).
- Rylands 1910 lists rival origins (the Agnus Dei banner, a cross "feared by demons", runic lots), all second-hand.
- Homeyer's page and plate numbers come from OCR and need checking against the MDZ scan.

**8c. Voynich X-like and Y-like signs.** Source: ZL3b, first reading of alternatives, 194,436 glyphs.
- **EVA x:** 41 glyph tokens. Pages: rosettes foldout 9, f57v 7, f66r 5, f46r 3. Position in the word: initial 10, medial 12, final 8, alone 11.
  - The coordinator's figure is about 119 ZL word tokens containing x. The gap probably comes from alternative readings ([x:...]) and counting conventions; it was not resolved.
- **EVA v:** 15, of which 14 on f57v.
- **Ring signs @169-@172:** 5-6 each, almost all on the f57v ring 3 (plus f66r for @169 and @172).
- **The ring position-6 sign** transcribed x (lambda with a bar) accounts for 4 of the 7 f57v x.
- **v2 masters with a diagonal 4-arm crossing** (detector only, unreliable): @176, @244, d, m.
- **By eye: the f85v/86r toothed ring** (data56 `85v-and-86r-foldout_69`) holds a three-stroke Y-like figure: three straight strokes from one point, one of them hooked. The project owner paired it with Unicode U+1F709 aqua vitae, but there is **no period form available**: neither data99 nor the period sets has a dated pre-1450 aqua vitae or "V with terminals". The Unicode form is a post-period form (1620-1720 tables).
- **data56 objects** described with "crossing", "fork", "Y" or "V": 14.
- **Alchemical signs with a saltire crossing:** 19 by the detector, e.g. the Dpre tin, iron and alum signs.
- **"Alembic XX":** not found as a sign. The alembic items in data99 are apparatus drawings.

**8d. X and Y in the grammar.**
- The X rules (add_cross, merge_X) were never selected for any set: contribution 0.
- The Y merge (merge_Y) helps several sets more than it helps the pseudo-scripts (raw p): cipher_pre1450 +6.8 bits (p 0.001), lavinde_k03 +5.4 (0.001), cappelli +6.3 (0.001), runes +5.9 (0.001), alch_later +9.4 (0.009), goth_tex +5.5 (0.023).
- merge_Y explains Voynich glyphs as "source sign + a forked half", mostly for p, t and the bench gallows, whose right half is a forked or looped stem.
- It does not lift any set above null as a whole, and the merchant-mark sets use it as heavily (14 pairs in marks_later) while their overall fit is poor.
- Reading: a forked half-glyph is a useful part for describing the Voynich inventory. That does not show the glyphs were made from Y-marks.

## Figure

`results100/pairings.png` has two kinds of row:
- **Set rows:** for the highest-z sets, source sign | edited source | Voynich v2 master | real crop (binarised, `results92/crops.npz`).
- **Named rows:** cipher or Cappelli sign | best-rule edit | Voynich query | The project owner's own flip.

Every row is labelled "candidate, not a reading".

## Deviations

1. Only 25 of the 37 round-27 null scripts have a font here. 11 scripts with installed Noto fonts were added: Balinese, Javanese, Meetei Mayek, NKo, Ol Chiki, Oriya, Sundanese, Thaana, Yi, Hangul jamo and Bopomofo. That gives 36 coherent scripts. Meetei Mayek is the script that beat Latin capitals in PC2.
2. PC3 (Glagolitic) was not run: there is no Glagolitic font.
3. The v3 masters were merged during the run. The fit uses the v2 core masters. L4 uses the v3 Hand-3 x because the project owner's save names it.
4. A JSON serialisation bug (numpy bool) lost the first complete fit. It was rerun unchanged, with the cipher sets added as the addendum allows. Only the rerun numbers are reported.
5. The sh/ch statistic (1062) was computed a few minutes before its paragraph was added to the addendum. It is not a distance; the order is noted.
6. Simeone de Crema (1401) is not available locally. Briquet watermarks, notarial signs and Homeyer house marks landed in data101 during the run and were not added.
7. The X/Y labels were made by two sonnet subagents from contact sheets carrying only ids. The second pass was blind to the first.
8. Date-gradient controls: CIs were bootstrapped for the Voynich and Latin targets only; the other control targets report z. Tier b holds only 12 signs (LJS 226), so its excess is smaller in magnitude for every target.
9. The report file could not be written by the subagent tool and was written by shell. The text is also in the PR description.

## Limits

- The method finds a source alphabet but did not recover synthetic edit grammars. A null here is not evidence against derivation by edits; it says those edits are not visible to this distance with this vocabulary.
- D is a coarse 48-grid distance. Multi-piece signs are penalized for their component count.
- Fonts and 19th-c. drawings stand in for medieval forms. Marks were used whole, not as parts.
- The pooled null is anti-conservative (calibration 6 of 36); the coherent-script criterion is the stricter one.
- The named pairs were chosen by eye from many tiles. Their p values are biased downward and none survives Holm.
- No result here bears on meaning. A shape match is not evidence of contact, derivation or reading.
