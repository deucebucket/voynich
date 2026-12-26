> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 100 preregistration: a consistent modification grammar from a source sign set to the Voynich glyphs (issues #123, #181, #183)

Written and merged **before any round-100 distance, edit cost or MDL value is computed**, and before any X or Y label is made. Deviations go in the report's "Deviations" section. Shapes only: no Voynich glyph is given a sound or a meaning, nothing is deciphered, and every pairing shown is labelled "shape derivation candidate, not a reading".

Other sessions write data-preparation scripts `scripts100/1000-1019_*` (provenance, Briquet, period scripts). This round uses `scripts100/1050-1069_*` and writes only `results100/derived/` so nothing collides.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]
>
> (correction: the motif he means is the X / saltire; the Y/fork count is kept as secondary)

## Question

Earlier shape rounds (45, 57B, 61, 92, 99) asked "is glyph X close to sign Y". For a script **derived** from another, the right question is different: is there a **consistent modification grammar**, a few kinds of edit reused across many pairs, that maps a source sign set onto many Voynich glyphs, better than the same machinery maps unrelated scripts onto them?

## 1. Representation

- Every glyph (source sign, null letter, Voynich master, control glyph) is reduced to a **stroke graph**: crop to ink, fit the longer side to 80 px on a 112 px canvas, Zhang-Suen skeleton (`scripts27/271_shape_sheet.zhang_suen`), spurs under 8% of the ink height pruned, then traced into branches between end points and junctions (pure loops traced as one closed branch).
- Every glyph is then **re-rendered with one uniform pen** (skeleton dilated by a 5 px disc on the 112 canvas) so font weight, serifs and ink spread do not count. Edits act on the skeleton before the pen.
- Distance after editing: the round-45 combined shape + structure distance D (`scripts45/451_shape_test.py`, constants from `scripts92/lib92.metric()`; D = 1 is a typical random letter pair).
- Voynich inventory (targets): the 27 round-92/99 core v2 masters (`results30/v2`: a c d e f g h i k l m n o p q r s t v x y ch sh cth ckh cph cfh). v3 masters are not merged at prereg time, so v2 is used; real crops (`results92/crops.npz`) are used only in the figure, for checking. `qo` is a sequence, not a glyph, and is left out.

## 2. Edit vocabulary (typed, fixed in advance)

A **rule** is a pair (orientation, modification).

- **Orientations (8):** identity, rotate 90 / 180 / 270, mirror left-right, mirror top-bottom, transpose, anti-transpose (the dihedral group: "rotate/mirror by a fixed angle").
- **Modifications (14):** `none`; `drop_short` (remove the shortest terminal branch); `drop_long` (remove the longest terminal branch); `add_loop` (circle of radius 0.12 H on the topmost end point); `add_bar` (horizontal bar over the top, ink width); `add_plume` (quarter-circle curl of radius 0.2 H to the right of the topmost point); `add_tail` (hook from the lowest point curling left); `add_fork` (the **Y part**: two arms at +-30 deg from vertical, length 0.25 H, on the topmost end point); `add_cross` (the **X part**: a saltire, two diagonal strokes of length 0.35 H crossing at +-45 deg, centred on the main staff at 0.3 H below the top; a crossed staff); `close_bowl` (join the two nearest end points); `open_bowl` (cut the largest enclosed loop at its top); `straighten` (each branch replaced by its polyline, eps 0.06 H); `curl` (each branch smoothed by a moving average of 1/4 of its length, ends fixed); `simplify` (fast-cursive: prune terminal branches under 0.2 H, join end points closer than 0.12 H). H = ink height of the skeleton. If a modification has nothing to act on (no end point, no loop), it returns the glyph unchanged.
- **Merge (3 rules):** `merge` (a Voynich glyph = two source signs side by side: the target is cut at its lowest-ink column between 30% and 70% of its width; left and right halves are matched separately, identity orientation, cost 0.5 (D_left + D_right)); `merge_Y` (one half matched to a source sign, the other half to the fixed **Y part**: a forked staff drawn as a vertical stem with two arms at +-30 deg); `merge_X` (the same with the fixed **X part**: a saltire, two diagonals crossing at their midpoints).
- 8 x 14 + 3 = **115 rules**. The rule (identity, none) is always in the grammar.

## 3. MDL objective (the statistic)

For a source set S of size k and the 27 targets:

- Grammar cost: each rule in the grammar G other than identity costs c_g = log2(115) + 3 bits.
- A target explained by source s under rule r in G costs log2 k (name the source) + log2 |G| (name the rule) + lambda x D(r(s), target) bits; merges add log2 k for the second sign (`merge`) or 0 (`merge_Y` / `merge_X`, the part is fixed).
- An unexplained target costs K = log2 k + lambda x 1.0 (as expensive as a random-typical pair under identity).
- lambda = 20 bits per unit of D (primary); 10 and 40 secondary.
- **One-to-few:** each source sign may serve at most 2 targets (capacitated assignment, Hungarian on targets x (2 copies of each source + 27 "unexplained" columns); for `merge` only the left sign is capacity-counted).
- Search: forward greedy over the 114 optional rules on the uncapacitated objective (add the rule that lowers total bits most, stop when none does), then the final description length L(S) is the capacitated assignment under that grammar.
- **Gain** G(S) = 27 K - L(S) (bits saved relative to coding every target from scratch).

## 4. Inventory size and complexity matching; nulls

- Complexity = skeleton length on the 112 canvas. k = min(|S|, 24). Sets larger than 40 are first reduced to 40 members by a seeded draw (seed 100) so merges stay tractable; then R = 20 random size-k subsets (seed 100) are drawn; observed statistic = mean gain over the R subsets (R = 1 if |S| <= k).
- **Null pool:** the round-27/45 null scripts (`lib92.null_scripts`, 37 scripts, up to 36 letters each, data27 fonts), rendered with the same pen.
- **Primary null (pooled pseudo-scripts):** for each of the R subsets, a pseudo-script of k null letters drawn from the pool, each matched to one subset member's complexity decile (deciles of the pool); a null replicate = mean gain over R such pseudo-scripts. B = 1,000 replicates. p = (1 + #{null >= obs}) / (B + 1), with null mean, sd, z, ratio.
- **Coherent-script null (required as well):** each null script with at least k letters gives R complexity-matched size-k subsets (nearest unused complexity) and a mean gain; S's rank among the scripts, and z against them.
- **Shuffled-glyph control (secondary):** 5 scrambled Voynich inventories (each master's skeleton branches cut apart, each rotated by a random angle about its centre and shifted by up to 0.2 H, seeds 1-5): same stroke stock, configuration destroyed. Reported: G(S, Voynich) - mean G(S, scrambled), for S and for the null scripts.
- **A source set "beats null"** only if its Holm-adjusted pooled p < 0.05 across the primary family **and** its gain is above every coherent null script.

## 5. Source sets

Primary family (Holm across all of them):

| id | set | source | date of the forms |
|---|---|---|---|
| goth_tex | Gothic textura lower case (3 typefaces pooled) | data45 `gothic_textura_fonts` | modern faces after 15th c. models (partly) |
| goth_frak | Gothic fraktur lower case (3 faces pooled) | data45 `gothic_fraktur_fonts` | modern faces, later tradition |
| cappelli | Cappelli abbreviation signs (52) | data45 `cappelli_abbrev_signs` | drawn 1901 after 14th-15th c. MSS (partly) |
| alch_pre | alchemical signs, dated pre-1450 (85) | data99 Dpre (Marc. gr. 299) | 10th-11th c. MS |
| alch_later | alchemical signs, dated later (22) | data99 Dlater (BnF gr. 2327) | 1478 |
| alch_uni | alchemical signs, Unicode (116 + 7 metals) | data32 (lib99.unicode_set) | 17th-18th c. tables |
| planet_apoth | planetary/zodiac + apothecary signs (Unicode) | data32 `planetary_zodiac` + `apothecary` | modern renderings, undated forms |
| latin_min | Latin minuscule a-z (Noto Serif) | font | modern |
| roman_num | Roman numerals: Unicode lower-case numeral signs i v x l c d m and the archaic forms (U+2170-217F singles, U+2180-2188) + data27 `latin_ms_number_marks` | font + data27 | mixed |
| marks_pre | Hudd merchant marks with year < 1450 (241) | data31 | deed/seal year < 1450 |
| marks_later | Hudd merchant marks with year >= 1450 | data31 | deed/seal year >= 1450 |

Secondary (reported, not in Holm): Rziha masons' marks pre-1450 / later (data32), runes (data32), Latin capitals, Greek minuscule. Period script sets (cursiva, bastarda) and verified Cappelli glosses are being built by other sessions; if not merged when the run starts they are listed as "not available", not as negative. Merchant marks are whole composite figures, not parts; the X (saltire) and Y (fork) parts (section 2) are the mark parts built into the vocabulary.

Pre-1450 vs later are always reported in separate columns (alch_pre / alch_later, marks_pre / marks_later, masons pre / later).

## 6. Positive and negative controls (gates first)

- **PC1 synthetic cipher alphabet (gate):** 5 seeds (101-105). Source: Latin a-z in Liberation Serif. Target: Latin a-z in Noto Sans, each letter edited by one of 3 randomly drawn non-merge rules of the vocabulary (or left unedited with probability 0.25), then the round-45 warp (scale 0.9, shear 0.12, rotate 6 deg) and the pen. Gate: for every seed the Latin source beats null (pooled p < 0.01 and above every coherent script). Grammar recovery reported as recall of the 3 true rules in the recovered grammar (orientation and modification both right; also modification-only); pass if mean full recall >= 0.5.
- **PC2 Cherokee syllabary vs Latin capitals (gate):** target = 40 Cherokee letters (Noto Sans Cherokee, seeded draw of 40 from U+13A0-13F4); sources Latin capitals (Noto Serif) and Greek capitals. Cherokee is removed from the null pool for this control. Gate: Latin capitals pooled p < 0.01 and above every coherent script. Greek capitals reported.
- **PC3 Glagolitic vs Greek minuscule (reported, not gated):** target = Glagolitic (data27 font, null-pool letters); source Greek minuscule; Glagolitic removed from the null pool. The Greek-minuscule origin of Glagolitic is debated, so this is not a gate.
- **Negative controls (reported):** Latin minuscule as source against 5 unrelated scripts as targets (Ethiopic, Thai, Tamil, Georgian, Armenian; each removed from the null pool for its own test): expected not to beat null; false-positive count reported. Calibration: each null script as source against the Voynich targets, scored against the rest of the pool (false-positive rate at pooled p < 0.05).
- If PC1 or PC2 fails, the Voynich readouts are reported as not interpretable.

The project's text controls (Bede, Dante, encrypted Latin, Timm fake, shuffled Voynich) do not apply to a glyph-shape test; the synthetic and historical derived alphabets, null scripts, scrambled Voynich and calibration are the controls here (as in rounds 45, 61, 92, 99).

## 7. Readouts

Per source set: mean gain, pooled null mean/sd/z/ratio/p, Holm p, coherent rank and z, scrambled-control difference, the recovered grammar (rules with how many pairs use each), the top pairings (lowest D) with their rules. Figure `results100/pairings.png`: for the best sets, source | rule | edited source | Voynich master (| real crop), each labelled "shape derivation candidate, not a reading". Sensitivity: lambda 10 / 40.

## 8. X / saltire sub-test (primary motif) and Y / fork sub-test (secondary); exploratory

the project owner first said Y, then corrected to X: [project hypothesis, see Research Questions in the ledger]. X/saltire is the primary motif of this section; the Y/fork labels are kept as a secondary motif (same procedure).

**8a. Labels on the marks.** *X motif:* two straight strokes crossing diagonally (saltire, St Andrew's cross), including crossed staffs, an X set on a staff, an X formed by crossing streamers or bars; an upright + cross does **not** count (recorded separately as `plus`), nor a V or a fork. Per mark: `has_X` (yes/no/unclear), count, position on the main staff (top / middle / foot / no staff), kind (`crossed_staff`: the X is made by two staffs crossing; `x_on_staff`: an X attached to or across a staff; `x_free`: an X with no staff), context (`standalone`: part of the mark's own figure; `hidden`: inside a larger figure such as a shield, crest, monogram or letter). *Y motif:* a staff splitting into two arms (Y, inverted Y, crow's-foot, rune-like algiz forms and inversions); a cross or a V without a staff does not count; `has_Y`, count, position, context. Every Hudd mark (488, data31) and every Rziha masons' mark (1136, data32) is labelled by eye from contact sheets. A second **blind** pass (another labeller who does not see the first labels) on a seeded 20% sample (seed 100) gives agreement (raw and Cohen's kappa for has_X and has_Y). Frequencies reported pre-1450 vs later (Hudd year; Rziha style period) separately.
**8b. Literature.** What Homeyer (*Die Haus- und Hofmarken*, 1870), Hudd's own introduction (1911) and other sources say about the saltire/X and the forked staff in merchant and house marks (incl. rune-derivation claims), with **period evidence** (marks and documents of the time) kept apart from **19th-20th c. readings**.
**8c. Voynich X-like and Y-like signs.** Counted from the corpus and earlier catalogues: EVA x (rare; round 42 found hand 5's few on one page), the f57v ring position-6 sign transcribed x (lambda-like with a bar), the ring sign @172 (Y/lambda-like), EVA v and the ring v, the f1r red V marks, crossing strokes in gallows and drawings, data56 objects described with an X/cross/fork/Y/V, and the alchemical X-like signs of round 99 (e.g. the alembic XX). Counts, positions and by-eye notes.
**8d. X and Y in the grammar.** X rules: `add_cross` (8) and `merge_X`; Y rules: `add_fork` (8) and `merge_Y`. For each source set: is an X / Y rule selected, how many pairs use one, and the contribution = L(S without those rules) - L(S with them), compared with the same quantity over the pooled null (p as section 4). Exploratory: raw p, no Holm.

## 9. Limits stated in advance

- The edit vocabulary is a small, hand-chosen set of geometric operators; a real derivation may use edits not in it (and then shows up as no gain), and generic edits (rotation, drop a stroke) can make unrelated shapes look close (which the nulls are there to price).
- Fonts and 19th-c. drawings stand in for medieval forms; marks are composite figures; Voynich masters are traces of v2.
- A grammar that beats null is evidence of a systematic shape relation between inventories, not of contact, derivation or meaning, and no reading of any glyph follows from it.
- 8a labels are by-eye judgements (the motif was changed from Y to X by the project owner before any label was made); 8b separates documents of the period from later interpretation but depends on the sources reachable without bot checks.
