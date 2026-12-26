> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 41 preregistration: census of parts in dated merchants' marks (issues #181, #183)

Written and merged before any label is made. Descriptive census against permutation nulls. No meaning is assigned to any mark or any Voynich glyph. Candidate readings are named only to be tested.

## The project owner's idea (issue #181, described)

the project owner's saved equation `h4o` (Symbol Lab, v1): Pisces (U+2653) + Jupiter medieval 4-form + Sun (U+2609) = Hudd 211 (Richard Hatter or Richard Haddon, Bristol, deed 26 Oct 1442). Reading: the mark's two curved crossbars = Pisces, the sign-of-four flag = Jupiter's 4-form, the orb = Sun. Competing reading (Hudd): initial H + sign of four + orb.

The project owner: [project hypothesis, see Research Questions in the ledger] (it is not in the issue #181 comments as retrieved, so the source is the round brief. The sail reading is not tested here, only the astrology-symbol co-occurrence it predicts).

Queued test from the issue: "across pre-1450 merchant marks, do zodiac-shape + ruling-planet pairs (Pisces/Sagittarius-Jupiter, Aries/Scorpio-Mars, Taurus/Libra-Venus, Leo-Sun, Cancer-Moon, Gemini/Virgo-Mercury, Capricorn/Aquarius-Saturn) co-occur more than chance?"

## Material

- Hudd, Bristol Merchant Marks (1911), `data31/merchant_marks/` (488 marks, `marks/<n>.png`, `index.json`). Group A = the 241 marks with `pre1450 == True`. Group B = a random sample of 150 of the 193 marks with `pre1450 == False` (seed 41). The 54 undated marks are excluded. The `year` field is the deed or seal date, not the mark's origin (index flag); "dated" always means that.
- Rziha masons' marks, `data32/masons_marks/`: 169 marks flagged pre-1450 `yes`, 917 unverified. Not labelled in this round (single labeller, time); reported as a limit, not as evidence either way.
- Voynich side: `results30/parts/` (stroke parts with anchors), round 28 gallows feature table `results28/features.json`, round 33 `results33/`. Descriptive only.

## Labelling (one labeller, by eye, from the PNGs, contact sheets of 20 marks)

Labels are written before any test statistic is computed (`results41/labels.json`), by a script that only parses the label file. Each mark gets a staff code and a list of part tokens `part:position`.

Staff: `S0` none, `S1` one main vertical stem, `S2` two or more stems. Where a mark has several stems, positions refer to the tallest.

Position on the staff: height `T` (top end / above the top), `U` (upper third), `M` (middle third), `F` (foot, lower third and below) and side `L`, `R`, `C` (centred / crossing the staff or both sides). Token form `part:HS`, e.g. `bar_s:UC`.

Part vocabulary (fixed now):
- `bar_s` straight crossbar; `bar_c` curved crossbar (arc, bow, crescent); `bar_h` crossbar with hooked or turned-down ends; `bar_d` diagonal bar or stroke.
- `four` sign of four (a 4-shaped head: staff plus a diagonal/angled stroke plus a bar, any orientation); `four` side is `L`/`R` of the flag.
- `streamer` pennant, flag, chevron, V or zigzag attachment.
- `orb_p` plain circle, `orb_s` circle with the staff through it, `orb_x` circle with a cross, `orb_d` circle with a dot or centre mark, `orb_o` other circle/ring; `orb` flag derives from any of these.
- `cross_top` a cross (two arms) terminating the staff at the top; `shield`; `init:X` an initial letter (letters named); `loop` a closed loop that is not an orb; `base2` two-legged base (staff splits at the foot); `foot_hook` hook at the foot; `star`, `heart`, `tri` triangle.
- Gestalt flags, conservative (labelled only where the shape is the standard sign without squinting; ambiguity means no label): zodiac `Z:aries|taurus|gemini|cancer|leo|virgo|libra|scorpio|sagittarius|capricorn|aquarius|pisces`; planet `P:jupiter|mars|venus|sun|moon|saturn|mercury`. Pisces `)(`, Aries horns, Taurus circle+crescent, Jupiter 4, Mars circle+arrow, Venus circle+cross, Sun dot-circle, Moon crescent, Saturn h-with-cross, Mercury circle+cross+crescent.

The gestalt flags are a risk: the labeller knows the hypothesis. Two safeguards: the conservative rule above, and the second pass (below) done on re-ordered sheets without the first labels in view. The test (b) is also reported under a strict variant that drops all Z/P labels not seen in both passes.

## Own consistency (kappa)

A random 15% of the labelled marks (seed 4141, from both groups pooled) is relabelled in a second pass, shown in a different order, labels from pass 1 not consulted. Cohen's kappa per binary feature (staff present, bar present, curved bar, hooked bar, four, orb any, orb with staff, orb with cross, cross_top, shield, init, loop, base2, streamer, Z any, P any) and the mean over features with at least 3 positives in either pass; position agreement (exact token match) reported separately. A feature with kappa below 0.4 is reported as unreliable and no conclusion rests on it.

## Tests

Counts are over marks (not tokens). Pre-1450 (A) and later (B) reported separately; pooled only as a third line.

(a) Flag + orb. Statistic: among marks with S1, number with both `four` and `orb`; frequency of each. Independence: 2x2 table, odds ratio with Haldane 0.5 correction, 95% interval by 10,000-draw bootstrap of marks, and a permutation null (10,000 shuffles of the orb column across the marks, `four` fixed) giving the expected joint count, sd, z and a two-sided p; Fisher exact reported alongside. Secondary: the same over all marks regardless of staff code; and "on one staff" = joint and tokens `four` and `orb` in the same mark with S1 (marks with S2 are listed separately, not forced to one staff).

(b) Rulership. Pairs: marks with at least one Z and at least one P label. Statistic: number of marks with at least one ruling pair (Pisces/Sagittarius-Jupiter, Aries/Scorpio-Mars, Taurus/Libra-Venus, Leo-Sun, Cancer-Moon, Gemini/Virgo-Mercury, Capricorn/Aquarius-Saturn), against a null that shuffles the P label sets across the marks that carry any P label (10,000 shuffles; every mark keeps its own Z set). Also the baseline: share of all zodiac x planet pairs that are ruling pairs (14 of 84 = 16.7%). Where fewer than 5 marks carry both kinds, the result is reported as "too sparse to test" with the exact count, not as a null result.

(c) Part-position grammar. Table of part by height by side with counts and shares, A and B. For each part, a position-concentration statistic: the share of its tokens in its modal height cell against a null of heights drawn from the pooled height distribution of all part tokens (10,000 shuffles of height among tokens of the same mark group), reported as z. Voynich comparison is descriptive: for each mark part, whether `results30/parts` or the round 28/33 features hold a counterpart (same stroke type) and whether its anchor sits at the same relative height on the stem. No Voynich counterpart is claimed unless both type and relative position are given; counterparts are "similar", "not similar" or "not testable", never "same".

## Controls and limits (stated in advance)

- The positive control for (a) is an artificial one: from the labelled marks, a synthetic set where `orb` is copied from `four` for a random 30% of marks; the test must flag it (p < 0.01). The negative control is the shuffle itself. The positive control for (c) is a synthetic part table with a planted position; for (b) a planted 3x enrichment of ruling pairs on a copy of the label table.
- One labeller; labels are not blind to the hypotheses; Bristol only, dated by deed or seal; Hudd's drawings are redrawn from seals and lead, not photographs; Rziha not labelled; the zodiac and planet shapes in marks are generic strokes (a V, an arc, a circle) and many can be read as such shapes by accident; a null on (b) says these pairs are not enriched in this sample, not that no one meant them.
- All marks labelled before testing; no label is changed after a statistic is seen. Any exclusion is listed.
