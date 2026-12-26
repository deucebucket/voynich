> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 57 preregistration: what the parts of merchants' marks meant, and whether marks were differenced within families (issues #181, #183)

Written and merged before any family, date or office statistic is computed and before the 43 missing marks are labelled. No meaning is assigned to any Voynich glyph. Readings of mark parts are reported from sources, tiered as period evidence, scholarship or speculation; they are not assigned by this round.

## Owner's words (verbatim)

the project owner: [project hypothesis, see Research Questions in the ledger]

## Material

- Hudd, Bristol Merchant Marks (1911): `data31/merchant_marks/index.json` (488 marks; `owner`, `owner_basis`, `year`, `date_text`, `text`) and `marks/<n>.png`.
- Part labels: round 41 pass 1, `results41/labels.json` (`pass1`, 391 marks: all 241 dated before 1450 and a random 150 of the 193 dated 1450 or later). Token vocabulary as in `scripts41/REPORT41_MARK_PARTS.md` (bs/bc/bh/bd crossbars, ct cross on top, four, str streamer, op/os/ox/od orbs, init, lp loop, b2 two-legged base, fh foot hook, xf free cross, sh shield, star, heart, tri, cres, pict; P:/Z: gestalt flags).
- New labels: the 43 dated marks of 1450 or later that round 41 did not sample are labelled in this round with the round-41 vocabulary, from contact sheets that show only the Hudd number (no owner, date or text), before any statistic below is computed. File `results57/labels57_extra.txt`, merged with pass 1 into `results57/labels_all.json`. After that, every one of the 434 dated marks is labelled. The 54 undated marks are excluded from all tests (as in round 41).
- `docs/history/people/*.md` (research notes, currently Richard Hatter and Thomas Beaupyne) are read for kin facts; any kin link taken from them is listed by name in the report.
- Voynich: `data10/corpora10b.json`, view `voynich_running` (corpus 10b). Controls: `latin_bede`, `italian_dante`, substitution-encrypted Bede (`lib10.substitution_encrypt`, seed 1), Timm-style fake (`scripts23/sf23/nulls.py:timm_tokens`, seed 8, from voynich_running) and a within-page token shuffle of voynich_running (`lib10.shuffle_tokens`, seed 20261117).

## Part A: literature

Sources consulted are listed in a table with year, access and tier: **period** (written by or for people who used marks, before about 1700: statutes, wills, deeds, guild or Hanse rules), **scholarship** (1800s to today, with stated evidence), **speculation** (claims without period evidence, including popular and web sources). For each part (sign of four, cross on top, orbs, streamers, number of crossbars, initials, two-legged base) and for inheritance and differencing, the report states what each tier says and says plainly when no period evidence was found. Sources behind bot checks or paywalls are listed as not consulted; no bot check is bypassed. Homeyer (1870), Hudd's introduction (local copy of the 1911 volume), Girling (1964) and Elmhirst (1959) are tried first.

## Part B: tests on Hudd

### Variables (fixed now)

- Mark parts: the token list of a mark with positions dropped and P:/Z: flags removed (they are derived readings, not strokes). `init` counts as one part per letter as labelled.
- **Bars** = number of bs + bc + bh + bd tokens (this definition reproduces the brief's pre-1450 counts 0:128, 1:61, 2:39, 3:11, 4:2). Secondary: bs + bc + bh.
- **Distance** between two marks = size of the multiset symmetric difference of their part types (the number of parts to add or remove to turn one into the other). Distance 1 is "one stroke-part added or removed". Secondary: multiset Jaccard distance.
- **Period bins** of 50 years by `year` (the deed or seal date, not the mark's origin).

### Owners, persons and groups (rules fixed now, applied by script)

1. Owner name: `owner` when `owner_basis` starts with `hudd_text`; else the seal inscription with Latin normalised (strip S/SIGILLUM/SIGILL, genitive endings -I/-IS to a nominative stem, DE/LE kept as particles); else the first match of `(seal|mark|signet) of <Name>` in `text`; else the first "Firstname Surname" in the first sentence of `text` with Firstname in a fixed list of common medieval English first names. Otherwise unknown (excluded from group tests).
2. Surname key (primary): lowercase, particles de/le/atte/ap removed, y to i, doubled letters collapsed, final e removed. Secondary key: first letter plus consonant skeleton (vowels, h, w, y dropped after the first letter).
3. Same person: same first-name key and surname key, years within 40.
4. Groups:
   - **G1 same person** (one person, two or more marks): a reference, not a family test.
   - **G2 surname kin**: two or more distinct persons with the same surname key. Primary family group.
   - **G3 documented kin**: G2 pairs where one entry has a kin word (son, father, widow, wife, relict, heir, brother, daughter, executor, uncle, nephew, grandson, kinsman) within 80 characters of the other owner's surname; plus links stated in `docs/history/people/`.
   - **G4 partners**: pairs of distinct-surname owners where one entry names the other owner (first name and surname) and the years differ by 10 or less. Secondary: pairs whose `date_text` is the same day (same deed).
   - Sensitivity: every test is rerun without entries containing "similar" or "same mark", because Hudd may have linked people because their marks looked alike.
5. **Office**: 1 if a sentence of the entry contains an office word (Mayor, Sheriff, Bailiff, Seneschal, Prepositor, Steward) and either the owner's surname or a sentence-initial "He"/"She". A hand check of 30 random entries is reported with its error count.

### Tests

- **B1 date.** Spearman rho of bars against year over the 434 dated marks and over staff marks (S1/S2) only; permutation p (10,000). Table of bars, bar-count distribution, and mean part count per period bin.
- **B2 family similarity.** For each group type, mean within-group distance over cross-person pairs (G1: within-person pairs) and the share of pairs at distance 0, 1 and at most 2. Null: reassign marks to the group slots at random, keeping group sizes, **only within the same 50-year bin** (primary; removes the era effect) and without strata (secondary). 10,000 permutations, one-sided p (within closer than null), z, ratio within/null.
- **B3 generations.** In G2 and G3, ordered pairs of distinct persons (earlier, later by year, at least 10 years apart): statistic D = mean(bars_later minus bars_earlier) and the share of pairs where the later mark's part multiset contains the earlier one's (superset: strokes added, none removed). Null 1: bar counts and part lists permuted among marks of the same 50-year bin (keeps the era trend). Null 2: years permuted within each family (order only). 10,000 each, two-sided p.
- **B4 office.** Mean bars and mean part count, office vs not, and the share with a sign of four, cross on top and orb; null permutes the office label within 50-year bins (10,000), two-sided p.

### Controls (B2 and B3 are not interpreted unless the positive control passes)

- **Positive control (simulated families).** Keep the real G2 group sizes and years. In each group, the earliest member gets a random real labelled mark from the same 50-year bin as founder and each later member (by year) gets the previous member's mark plus one `bs`; all other marks unchanged. 200 replicates, each tested with 2,000 permutations. Pass: B2 and B3 each detected (p < 0.01) in at least 80% of replicates. A weaker variant (each later member = previous ± one random part) is reported as power only.
- **Negative control (shuffled owners).** Owner identities shuffled across marks within 50-year bins, groups rebuilt by the same rules, B2 and B3 rerun; 200 replicates, 2,000 permutations each. Expected false-positive rate at p < 0.05 about 5%; reported.
- G1 (same person) is the natural reference: a person's own seals are expected to be close.

## Part C: Voynich parallel (descriptive only; no meaning, no derivation claim)

- Stroke-count series, counted on voynich_running tokens: gallows with one loop (k, f) vs two loops (t, p); with and without the left bar (k, t vs f, p); benched gallows (ckh, cth, cfh, cph); ch vs sh (plume); run lengths of i (i, ii, iii, iiii before n/r/l/m/other) and of e (e, ee, eee). Reported as counts and shares beside the mark bar-count distribution.
- **One-stroke minimal pairs.** Voynich one-stroke substitutions: k-t, f-p, k-f, t-p, ch-sh, ckh-cth, cfh-cph, ckh-cfh, cth-cph, and an i-run or e-run longer or shorter by one. Statistic: share of word types (frequency at least 2) that have another attested type at one such substitution, and the token-weighted share; position of the substituted glyph (word-initial, medial, final). Own null: 30 random sets of the same number of unit-pair substitutions drawn from the corpus's 20 most frequent units (mean, sd, z, ratio). Latin and Italian one-stroke set: n-m, c-e, l-t, i-l. Encrypted Latin uses the Latin set mapped through its key (identical to Latin by construction: a sanity check). Timm fake and shuffled Voynich use the Voynich set (the shuffle keeps the type inventory, so type-level shares are identical by construction: reported as such). Positive control: Bede with an n-to-m variant planted for 20% of its types (frequency at least 2) must raise its own-null z above 3.
- Mark parallel: the share of dated labelled marks that have another mark at distance exactly 1, and the heights of the added part in those pairs (round-41 positions), beside the Voynich minimal-pair share and positions. Reported as parallel structure only.

## Limits stated in advance

One labeller (labels not blind to the idea that bars carry meaning; the 43 new labels are blind to owner and date only). Owner names are machine-extracted from OCR and Hudd's wording; Hudd dated seals by deeds, so a year is a use date. Same surname is not proof of kinship. Hudd's drawings are redrawn. A family null result says differencing by bars is not detectable at these group sizes in Bristol, not that no family differenced its mark. Nothing here can say what a mark part meant to its owner; only the sources in Part A can, and the report keeps their tiers apart.
