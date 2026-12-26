# Round 20: real-text genre controls for doubling (#45) and refrain / line-end / template (#100)

**Question.** Round 19 found that Voynich doubles words above chance, has a line-final -m/-y class, and has no refrain and no template. Which genres that DO repeat (litany, charms, hymns, psalms) show that same combination on the same tests?

**Setup**
- **Tests:** the round-19 functions, imported unchanged (`scripts19/10_doubling.py` `analyze`, `scripts19/20_lineend.py` `analyze`, `scripts19/common19.py`). Nulls are 100 seeds per text (within-page word shuffle for doubling, line-order shuffle for refrain, within-line shuffle for S1). Pass rules are the round-19 pre-registered ones.
- **Two views per text:** natural lines (verse or line breaks, one page per piece), and the same word stream laid on the Voynich page/line skeleton (`lib10.apply_skeleton`, skeleton pages shuffled with seed 20201120, truncated to the text length).
- **Texts** (public domain Latin where possible; sources, licences and exclusions in `data20/SOURCES.md`):

| Genre | Content | Tokens |
|---|---|---|
| litany_all | Litaniae Sanctorum (modern Roman form) plus 4 early medieval litanies plus Lauretanae | 3,773 |
| litany_early | Arelatenses, Carolinae, "constitutae a patribus", Byzuntinae (10th c., Migne) | 1,710 |
| charms | 9 Old High German / Low German charms plus 2 Latin loricae | 1,186 |
| hymns_core | Ambrose (12), Notker sequences, Hildegard, Stabat Mater | 8,374 |
| hymns | hymns_core plus the Latin Library hymn page | 9,961 |
| psalms | Clementine Vulgate Psalter, one line per verse | 30,313 |

- **Not obtained:** (e) Nahuatl song text. No verifiably public-domain transcription of the Cantares Mexicanos was retrieved, so it was skipped.
- **Control status:** the round-19 positive controls (planted reduplication, planted refrain, planted template, copy-and-modify) passed on these functions. Here the litany serves as a natural positive for the refrain test (R z +26 to +28). Doubling has no natural positive in this set (see below).
- Scripts: `scripts20/10_build_genres.py`, `20_run_genres.py`, `25_crossline.py`, `30_table.py`. Results: `results20/genre_tests.json`, `crossline.json`, `summary_rows.json`, `summary_tables.md`.

## Table 1: doubling (same-line adjacent identical words)

Doubling counts are observed vs shuffle-null mean. Position is init/mid/final. Cross-line is identical neighbours that straddle a line break.

| text | tokens | doubles (obs v null) | ratio | z | near-copy around doubles (z) | words over-doubled | cross-line repeats (obs v null, z) | identical consecutive lines |
|---|---|---|---|---|---|---|---|---|
| **VOYNICH** | 35,070 | 285 v 221.2 | **1.29** | **+4.4** | 0.302 (+3.8) | chol, qokeedy | 6 v 28.9 (-3.9) | 0 |
| Bede (r19, pseudo) | 34,873 | 2 v 114.7 | 0.02 | -10.2 | 0.000 | - | 0 v 14.2 (-3.8) | 0 |
| Dante (r19, pseudo) | 34,873 | 15 v 261.7 | 0.06 | -14.6 | 0.000 | - | 1 v 33.4 (-5.8) | 0 |
| litany_all natural | 3,773 | 3 v 111.0 | 0.03 | -12.9 | 0.000 | - | **370 v 176.7 (+21.6)** | **469** |
| litany_all pseudo | 3,773 | 332 v 410.3 | 0.81 | -6.5 | 0.002 (-2.8) | lib (37 v 3.0) | 39 v 57.4 (-3.2) | 1 |
| litany_early natural | 1,710 | 2 v 73.7 | 0.03 | -9.7 | 0.000 | - | **370 v 160.4 (+23.8)** | **462** |
| litany_early pseudo | 1,710 | 318 v 330.0 | 0.96 | -1.2 | 0.000 (-3.3) | ora, lib | 50 v 43.6 (+1.6) | 2 |
| charms natural | 1,186 | 2 v 10.8 | 0.18 | -2.9 | 0.000 | - | 1 v 2.1 (-0.8) | 1 |
| charms pseudo | 1,186 | 3 v 12.1 | 0.25 | -2.6 | 0.000 | - | 0 v 1.7 (-1.4) | 0 |
| hymns_core natural | 8,374 | 7 v 29.5 | 0.24 | -4.7 | 0.154 (+4.8, 7 events) | - | 1 v 4.5 (-1.6) | 0 |
| hymns_core pseudo | 8,374 | 7 v 35.7 | 0.20 | -5.2 | 0.154 (+4.0, 7 events) | - | 1 v 4.5 (-1.6) | 0 |
| hymns natural | 9,961 | 49 v 33.4 | 1.47 | +3.1 | 0.024 (-0.1) | - | 2 v 5.6 (-1.5) | 5 |
| hymns pseudo | 9,961 | 45 v 47.3 | 0.95 | -0.4 | 0.026 (-0.2) | by | 6 v 6.0 (0.0) | 0 |
| psalms natural | 30,313 | 32 v 389.2 | 0.08 | -20.4 | 0.094 (+3.1) | - | 7 v 33.8 (-4.6) | 0 |
| psalms pseudo | 30,313 | 35 v 357.1 | 0.10 | -18.3 | 0.029 (-1.7) | - | 7 v 46.2 (-5.3) | 0 |

**Reading**
- **Only Voynich passes the doubling rule** (ratio >= 1.10 and z >= 4). No genre does. Every Latin genre has ratio <= 0.96, and most are far below 1.
- **Hymns (ratio 1.47, z +3.1) is not Latin refrain doubling.** 30 of its 49 doubles are "by by" (20) and "lully lully" (10) from an English lullaby on the Latin Library page. With that page removed (`hymns_core`) doubling is strongly avoided (ratio 0.24).
- **Hymns_core near-copy signal is based on 7 doubles** and is not weighted.
- **Litany repeats at LINE level, not word level.** The response ("ora pro nobis", "tu illum adjuva") sits on its own line, so the same-line doubling event does not see it. Across the line break the litany is highly repeated (cross-line z +21.6 and +23.8, 469 and 462 identical consecutive lines). Voynich is the opposite: cross-line repeats are depleted (6 v 28.9, z -3.9) and no line is identical to the next.
- **Psalms avoid doubling** (ratio 0.08). Fiat fiat and amen amen are too rare to register in a 30k-token text.
- **Charms are too small to test.** With 1,186 tokens the null is about 11 doubles, so only strong doubling could show. Treat the charms row as "no detectable doubling", not as a clean negative.
- **Pseudo litany rows:** the null is itself high (410, 330) because the same few words recur on every page. The result "no excess" there means no doubling beyond what word concentration already gives.

## Table 2: line-final enrichment, refrain R, template S1/S2

| text | n line-final enriched | top enriched (obs/n, z) | refrain R ratio (z) | refrain verdict | S1 (z) | S2 (z) | template verdict |
|---|---|---|---|---|---|---|---|
| **VOYNICH** | **15** | am (57/73, +18), dam, oly | 1.15 (+1.0) | **no_refrain** | 1.18 (+6.9) | 1.13 (+4.3) | weak_or_none |
| Bede (r19, pseudo) | 0 | - | 0.91 (-0.4) | no_refrain | 0.95 | 0.89 | weak_or_none |
| Dante (r19, pseudo) | 0 | - | 0.87 (-0.8) | no_refrain | 1.03 | 1.01 | weak_or_none |
| litany_all natural | 5 | nobis (180/192, +21), adjuva, eleison | 1.72 (+26.6) | refrain_supported | 4.11 (+59) | 0.87 (-3.6) | alignment_without_locality |
| litany_all pseudo | 0 | - | 1.38 (+4.7) | refrain_supported | 1.01 | 1.30 (+5.0) | weak_or_none |
| litany_early natural | 2 | adjuva (20/20, +8), ora (46/53, +7) | 2.01 (+27.7) | refrain_supported | 16.6 (+225) | 1.08 (+2.5) | alignment_without_locality |
| litany_early pseudo | 0 | - | 1.32 (+5.2) | refrain_supported | 1.08 | 1.47 (+5.0) | weak_or_none |
| charms natural | 0 | - | 15.6 (+8.3, tiny counts) | refrain_supported | 4.07 (+18.6) | 1.13 (+0.4) | alignment_without_locality |
| charms pseudo | 0 | - | 1.18 (+0.3) | no_refrain | 0.95 | 1.20 | weak_or_none |
| hymns_core natural | 0 | - | 0.92 (-0.1) | no_refrain | 1.74 (+5.6) | 1.03 | alignment_without_locality |
| hymns_core pseudo | 0 | - | 0.84 (-0.3) | no_refrain | 1.20 | 1.32 | weak_or_none |
| hymns natural | 0 | - | 5.64 (+6.6) | refrain_supported | 1.91 (+8.2) | 1.02 | alignment_without_locality |
| hymns pseudo | 0 | - | 1.81 (+1.8) | no_refrain | 1.25 | 1.48 (+3.2) | weak_or_none |
| psalms natural | 28 | ejus (145/448, +18), me (119/530, +13), suis | 1.48 (+5.9) | refrain_supported | 1.59 (+15.5) | 1.24 (+4.8) | alignment_without_locality |
| psalms pseudo | 0 | - | 1.41 (+3.3) | no_refrain | 1.11 | 1.24 (+4.5) | weak_or_none |

**Reading**
- **Refrain.**
  - Litanies show it strongly on natural lines (R ratio 1.7 to 2.0, z about +27). This is the genre the refrain test was built for, and the test detects it.
  - Hymns' refrain (R 5.6) is the same English-lullaby artifact. `hymns_core` has none.
  - Charms' R ratio of 15.6 rests on a handful of events in a 223-line text, so it is only suggestive.
  - Psalms give a mild R (1.48, z +5.9), which is verse-final formulae.
  - Voynich R is 1.15, z +1.0, so it has no refrain.
- **Line-final class.**
  - **Voynich has 15 enriched line-final words on its own lines.** The enriched set is a family of -m, -y and -ly endings.
  - **On a Voynich skeleton no genre has one.** All "pseudo" rows give 0, as expected: the lines are arbitrary there.
  - **On natural lines**, psalms give 28 enriched words (ejus, me, suis, eos, meae, ...: verse-final formula pronouns), litanies 2 to 5 (the response words, which are the refrain itself), and hymns and charms none.
- **Template.**
  - S1 on natural lines is large for litany and charms (4 to 17) because the same response sits in the same slot of consecutive lines. S2 is about 1, so it is alignment without locality.
  - No pseudo view passes both parts.
  - Voynich S1 1.18 and S2 1.13 are in the natural-text range seen in round 19 (1.15 to 1.45).

## Table 3: Voynich combination vs each genre

Voynich combination: (1) same-line doubling above chance, (2) a line-final enriched class, (3) no refrain.

| Genre | (1) doubling above chance | (2) line-final class | (3) no refrain | Matches |
|---|---|---|---|---|
| Voynich | yes (1.29, z +4.4) | yes (15 words) | yes | - |
| litany (natural) | no (0.03, repeats cross lines) | partial (the response words only) | **no, strong refrain** | no |
| litany (pseudo) | no | no | no (R 1.3 to 1.4) | no |
| charms | no (tiny text, not testable) | no | refrain not excluded (R 15.6, few events) | no, underpowered |
| hymns_core | no (avoided, 0.24) | no | yes | no (fails 1 and 2) |
| hymns (with English lullaby) | weak (1.47, z +3.1, below the z >= 4 rule; English words) | no | no (R 5.6) | no |
| psalms (natural) | no (avoided, 0.08) | yes (28, verse-final formulae) | no (R 1.48, z +5.9, mild) | no |
| psalms (pseudo) | no | no | yes | no |

**Verdict.** None of the genres shows Voynich's combination. The refrain genres (litany, hymn with refrain) repeat at line level and show no same-line word doubling. The genre with a line-final class (psalms) strongly avoids doubling and has a mild refrain. Latin hymns without the refrain page match only on "no refrain".

## Limits and disclosed choices
1. **Short texts.** The charms (1,186 tokens) and early litanies (1,710) have low power. Pseudo-skeleton views cover only part of the Voynich skeleton for texts shorter than 35,070 tokens. Psalms and hymns have 30k and 8-10k tokens.
2. **Charms are not Latin.** The charm set is Old High German and Low German with two Latin loricae. No clean Latin or Old English charm text was obtained: the Merseburg transcription has glued words and the Nine Herbs Charm page holds no text.
3. **Litaniae Sanctorum is the modern Roman form**, not medieval. The `litany_early` set (10th c.) is the medieval check, and it behaves the same way.
4. **Hymns had a non-Latin refrain** (English lullaby on the Latin Library page). Both `hymns` and `hymns_core` are reported, with `hymns_core` the primary Latin control.
5. **The page structure of each natural view** is one page per piece. Cross-line and identical-line counts were added here (`25_crossline.py`) because round 19's same-line event cannot see line-level repeats. They are a supplement, not a round-19 rule.
6. **No doubling positive control among natural genres.** Reduplication that exceeds a shuffle null was not found in any Latin genre, so the round-19 planted-reduplication and copy-and-modify controls remain the evidence that the doubling test can detect excess.
7. **Not done:** Nahuatl song text (no verified public-domain transcription), and Old English charms.
8. **Run-length statistics** (P(3+|2+)) are not interpretable here: genres have too few doubles (2 to 49).
