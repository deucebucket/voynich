> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 95: Voynich font v3 (second-pass masters, six families, distributable)

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger]

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger]

This is a tool round (a font), not a hypothesis test. No glyph is given a meaning. The one statistical part, which scribe's forms can be told apart (section 5), is reported as numbers against chance, a label-permutation null and planted controls.

Status: **v3 candidate, not frozen.** The fonts are built and installable. The project owner's up/down votes on every master are open in the workshop (`Rate glyphs`, 178 candidates). The `font-v3.0` tag waits until the core glyphs are rated (see section 7). The local vision-model second opinion is still running; its results go in a follow-up commit.

## 1. Prior art: did anyone else make a real font?

Yes, several. None is traced from the manuscript, open for modification, OpenType-aware, or per-scribe.

| Font | Author | Coverage | Encoding | Licence (as stated) |
|---|---|---|---|---|
| EVA Hand 1 (EVA1.TTF / Type 1) | Gabriel Landini, 1998 | basic EVA plus a 'splat' glyph | EVA ASCII, high ASCII | "free, but not public domain"; only unmodified redistribution; not in commercial packages |
| Voynich-EVAHandA / CurrierHandA | Landini, 1997 | Hand A in the EVA and Currier alphabets | EVA / Currier ASCII | same package terms (unverified) |
| Eva TTF (2025) and v101 TTF | Landini; Glen Claston | not stated | EVA / v101 | "for display on this web site, or for private use" (search snippet only; voynich.nu refused automated fetches) |
| Voynich (fontlibrary.org) | after Claston's v101, UTF-8 by W. Porquet | v101 | v101 | "Public Domain" (snippet; page unreadable) |
| Voynich Unicode and 4 sister fonts | Rebecca Bettencourt, Kreative Software (mapping 2019-06-20) | superset of EVA and v101 | plane-15 PUA U+FF400-FF51F | no licence file in the repository |
| Voynich Font | Megami Studios, 2008 | about 220 decorative glyphs | unknown | "Freeware, commercial use requires donation" |

Sources: as.up.krakow.pl/jvs/library/0-1-2007-08-28/EVA1.txt, luc.devroye.org/fonts-30407.html, ic.unicamp.br/~stolfi/voynich/alphabet-gabriel/eva.htm (the EVA definition), github.com/kreativekorp/voynich-unicode, fontlibrary.org/en/font/voynich, fontspace.com/voynich-font-f7143. Unicode L2, CSUR (evertype.com) and UCSUR (kreativekorp.com/ucsur) list no Voynich allocation. Kreative Korp's plane-15 range is the only published PUA mapping, so v3 carries its code points as a second cmap entry (numbers only, section 4). No outline from any of these fonts was looked at or used.

What v3 adds:
- outlines traced from the page images: registered medians of 8 to 61 real crops per glyph, with a completeness check;
- an open licence that allows modification (OFL 1.1);
- typed EVA ligating through OpenType (`rlig` / `liga`), including `@nnn;`;
- stylistic alternates;
- per-scribe families;
- a documented PUA map aligned with the only published one;
- 54 traced ZL odd glyphs, not just the basic alphabet.

## 2. Second pass per glyph (`scripts95/951_masters.py`)

**Crops.** The sources are every round-22 aligned spot of the 22 common units on the 90 aligned pages (all of them, the round-30 held-out pages included). The sample is hand-balanced, with at most 160 crops per hand and unit: 8,804 candidates. On top of these come the round-28 eye- and feature-labelled gallows variants and the paragraph-initial gallows (a wide window, for the roof). Each crop is taken with its **own ink only**: in a window around the box, an ink component counts as the glyph's when at least half of it lies inside the box. Components that only reach into the box are removed (3,570 crops had some removed). Flags:
- clipped (own ink at the window edge): 1,051;
- interline (more than 4% of the ink outside the line band): 1,177;
- box-cut (no own component, so the box ink is used): 951;
- joined (the component runs on into a neighbour): 2,213. These are trimmed 0.25 x-height outside the box.

The canvas is the round-30 canvas at 1.2x (x-height 48 px).

**Quality score.** 0.35 x shape correlation with the v2 master, plus 0.35 x skeleton coverage (complete strokes: the share of the v2 master's centre line that the crop has ink on), plus 0.15 x (1 - ink outside the expected shape), plus contrast, minus flag penalties. A crop is **clean** when it is not clipped, interline or box-cut and its coverage is at least 0.6: 5,633 of 8,804.

**Master.** The best 20 to 60 clean crops (all of them if fewer, minimum 8), drawn with a per-hand quota (square root of each hand's clean count), so herbal-A hand 1 does not fill the master. They are registered twice (ECC, euclidean, scale grid 0.94 to 1.06), and the master is the pixel majority. The vertical placement is the median ink bottom of the best crops as placed by their own line geometry.

**Completeness check.**
- Support D at each pixel = the share of the registered top crops with ink within 3 px.
- Every stroke in at least 70% of the crops (skeleton of D >= 0.7) must lie within 3 px of the master. A missing piece of at least 0.15 x-height is filled from the crops' own mean ink, or failing that drawn at pen width.
- Master skeleton with D < 0.4 is an extra stroke. Whole components with mean D < 0.4 are removed.
- A master whose kept crops agree weakly (mean IoU < 0.45) is a **soft master**: it is not used, and the v2 shape stays.

| glyph | candidates | clean | used | IoU mean | IoU v2 (aligned) | coverage before -> after | missing fixed / extra flagged | in the font |
|---|---|---|---|---|---|---|---|---|
| `a` | 539 | 391 | 60 | 0.756 | 0.938 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `d` | 597 | 451 | 60 | 0.725 | 0.89 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `e` | 601 | 304 | 60 | 0.748 | 0.877 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `f` | 39 | 31 | 20 | 0.417 | 0.642 | 0.996 -> 0.996 | 0 / 0 | soft: NOT used; hands 1,2 |
| `f_flatbar` | 14 | 11 | 11 | 0.501 | 0.652 | 0.997 -> 0.997 | 0 / 0 | used |
| `f_hook` | 11 | 8 | 8 | 0.368 | 0.493 | 0.947 -> 0.993 | 2 / 2 | soft: NOT used |
| `g` | 29 | 14 | 14 | 0.481 | 0.644 | 0.994 -> 0.994 | 0 / 0 | used; hands 1 |
| `i` | 515 | 291 | 60 | 0.78 | 0.913 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `k` | 512 | 437 | 61 | 0.648 | 0.807 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `l` | 533 | 408 | 60 | 0.711 | 0.891 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `lig_ch` | 542 | 320 | 60 | 0.723 | 0.854 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `lig_ckh` | 171 | 117 | 29 | 0.559 | 0.847 | 0.998 -> 0.998 | 0 / 0 | used; hands 1,2 |
| `lig_cph` | 47 | 23 | 20 | 0.439 | 0.571 | 0.984 -> 0.984 | 0 / 0 | soft: NOT used; hands 1 |
| `lig_cth` | 208 | 102 | 25 | 0.544 | 0.703 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2 |
| `lig_sh` | 398 | 242 | 61 | 0.565 | 0.772 | 0.994 -> 0.994 | 0 / 0 | used; hands 1,2,3,5 |
| `m` | 164 | 84 | 22 | 0.606 | 0.711 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `n` | 450 | 313 | 60 | 0.6 | 0.838 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `o` | 594 | 419 | 60 | 0.803 | 0.945 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `p` | 133 | 102 | 25 | 0.505 | 0.664 | 0.949 -> 0.992 | 2 / 0 | used; hands 1,2,3 |
| `p_flatbar` | 13 | 8 | 8 | 0.443 | 0.471 | 1.0 -> 1.0 | 0 / 0 | soft: NOT used |
| `p_hook` | 42 | 31 | 20 | 0.412 | 0.472 | 0.989 -> 0.989 | 0 / 0 | soft: NOT used |
| `para_f` | 2 | 0 | - | - | - | - | - | too few clean crops (0 < 8): not mastered, v2 shape kept |
| `para_k` | 17 | 15 | 15 | 0.374 | 0.534 | 1.0 -> 1.0 | 0 / 0 | soft: NOT used |
| `para_p` | 31 | 19 | 19 | 0.334 | 0.412 | 0.997 -> 0.997 | 0 / 0 | soft: NOT used |
| `para_t` | 29 | 21 | 20 | 0.503 | 0.59 | 0.969 -> 1.0 | 1 / 0 | used |
| `q` | 456 | 198 | 49 | 0.495 | 0.732 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `r` | 484 | 227 | 56 | 0.655 | 0.781 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `s` | 344 | 171 | 42 | 0.558 | 0.747 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3 |
| `t` | 484 | 384 | 60 | 0.63 | 0.825 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |
| `t_flatbar` | 23 | 20 | 20 | 0.379 | 0.543 | 1.0 -> 1.0 | 0 / 0 | soft: NOT used |
| `t_hook` | 154 | 128 | 33 | 0.479 | 0.564 | 0.989 -> 0.989 | 0 / 0 | used |
| `y` | 628 | 343 | 61 | 0.712 | 0.887 | 1.0 -> 1.0 | 0 / 0 | used; hands 1,2,3,5 |

Results:
- 31 glyphs were mastered and 23 are used. The 8 soft masters are not used: f, f_hook, p_flatbar, p_hook, t_flatbar, cph, para_k, para_p. Their crops disagree (several forms, or crops that keep a neighbour), and the median smears. para_f had no clean crop.
- Completeness: every used master covers at least 99% of the strokes that 70% of its crops share after the fix; 19 of 23 covered 100% before it. Fixes were needed on **p** (2 missing stroke pieces added) and **para_t** (1). The **f_hook** master had 2 missing and 2 weakly supported pieces, which is one reason it is not used.
- The per-hand masters (section 5) pass the same check; the lowest is ckh hand 1 at 0.945 before the fix.

**Vectors and metrics** (`scripts95/952_build_fonts.py`):
- Outlines: mask, then blur, 4x upsample and contour; light smoothing and Douglas-Peucker point reduction; then a Catmull-Rom curve through the kept points as cubic Beziers (CFF). TTF and WOFF2 are converted with cu2qu.
- Pen width: the crops come from darkness maps at about 26 px x-height, so every stroke is about a pixel wider each side. Masks are eroded 1 px. No stroke may be thinner than 0.6 x the median master stroke (median 10 canvas px); thin and broken strokes are widened along their own centre line.
- x-height is 400 units (the ink height of the unified 'o'). Glyphs whose ink bottom lies within 0.25 x-height of the baseline are snapped onto it, and gallows always stand on it. The gallows ascender median is 1,142 units; line ascent is 1,450 and descent -400.
- Sidebearings are 17 units each side and the word space is 376 units, from 12,648 measured in-word gaps (median 0.087 x-height) and 4,156 word gaps (median 1.028 x-height) on the same aligned pages. Round 81 measured 0.083 and 0.966 piece widths.
- 29 kerning pairs: pairs with at least 40 measured gaps whose median differs from the overall median by at least 12 units, capped at 0.2 x-height. Gallows are excluded, because their box often holds only the stem.

## 3. Variants kept to the side

Like forms are not separate letters; they are alternates of the letter:
- ss01: flat-bar gallows (p, f, t).
- ss02: hook gallows (p, f, t).
- ss03: mixed p (the median of all p forms; the base p is the two-loop p).
- ss04: paragraph (roofed) gallows. Only para_t has a usable master; the k, p and f roofs smear.
- `salt` lists every alternate of a glyph. Each alternate also has its own code point (U+E500-E50B).

Variant shapes: f_flatbar (11 crops) and t_hook (33) are v3 masters. p_flatbar, p_hook, f_hook and t_flatbar keep their eye-picked v2 shapes because their v3 masters are soft.

Other kept forms:
- The split bench halves `c` and `h` are the left and right halves of each family's ch master.
- The plume `'` is a zero-width mark over the previous glyph; `c'h` also gives sh.
- Round-35 alias groups keep their own code points and draw the group's one shape (9 aliases).
- The project owner's f57v composite (the ring l over d) is at U+E507.

## 4. Encoding and input

- Typing EVA gives the glyphs. `ch sh cth ckh cph cfh` and `@nnn;` ligate through `rlig` and `liga`, so this works in any OpenType renderer; it was tested with HarfBuzz.
- `qo` stays q + o. `.` and `-` are word spaces, `,` is a half space, and the IVTFF markup `! % { }` is zero-width.
- Every glyph also has a Private Use Area code point:
  - base letters at U+E200 + ASCII;
  - the plume at U+E227;
  - benches at U+E301-E306;
  - ZL odd glyph @nnn at U+E400 + nnn (the code number is the EVA number);
  - alternates at U+E500-E50B.
- Kreative Korp's plane-15 code points are second cmap entries for the 26 lowercase EVA letters, the apostrophe and 89 @-codes. Text encoded for "Voynich Unicode" therefore also displays.
- The full table is in `results95/font_v3/mapping.json` and `results95/font_v3/README.md`.
- v101 input is not supported: its ASCII clashes with EVA in one cmap.

## 5. Per-scribe masters and which forms tell the scribes apart

**Coverage.** Hand is per page (ZL $H, from `data/eva_words.jsonl`). The 90 aligned pages hold hands 1, 2, 3 and 5: 66 herbal hand 1, 16 herbal and 3 biological hand 2, 2 stars hand 3 (f112v, f115v) and 3 herbal hand 5. **Hand 4 has no aligned page**: its pages are zodiac and astronomical rings and labels, which round 17 could not line-map.

Clean crops per hand: 1 = 1,869; 2 = 1,771; 3 = 1,398; 5 = 595; 4 = 0. A hand gets its own master of a glyph with at least 8 clean crops (at most 40 used).

| Family | own masters | fall back to the unified master | v2 shapes shared by all six |
|---|---|---|---|
| Voynich Workshop (unified) | all | - | - |
| Hand 1 | 24 | 3 (f_flatbar, para_t, t_hook) | 64 |
| Hand 2 | 23 | 4 | 64 |
| Hand 3 | 21 | 6 (incl. cth, ckh) | 64 |
| Hand 4 | 0 | 27 (everything) | 64 |
| Hand 5 | 19 | 8 (incl. p, s, cth, ckh) | 64 |

'Voynich Workshop Hand 4' is therefore the unified font under another name, shipped so the six families are complete. Every fallback is listed in `fallbacks.json` and in each font's name-table description.

**Test.** Can a nearest-master classifier tell the hands apart from glyph shape alone?
- Every clean crop is registered to the unified master.
- Each hand's pages are split in half (5 seeded splits). Per-hand masters are built from the train half; test crops go to the nearest master by correlation.
- Score: balanced accuracy vs chance 1/k.
- Null: hand labels permuted among pages (30 draws). A draw is kept only when the same hands pass the crop minimums, so the chance level is the same.
- Positive control: hand-1 pages split in two, one half sheared by 0.18 (a planted scribe difference).
- Negative control: the same split with no shear.

Hand and section are confounded (hand 3 is stars-only here), so the **herbal** scope holds section fixed. It covers hands 1, 2 and 5, and only 1 and 2 for most glyphs.

Controls: the planted shear is found at 0.67 to 1.00 (median 0.93), and the unplanted split gives 0.41 to 0.65 (median 0.51, chance 0.5). The method sees a scribe-like difference when there is one, and does not invent one.

| glyph | all pages: hands / bal. acc / chance / null (draws) / z | herbal: hands / bal. acc / chance / null (draws) / z | planted / unplanted |
|---|---|---|---|
| a | 1/2/3/5 / 0.406 / 0.25 / - (0) / - | 1/2 / 0.541 / 0.5 / 0.519 (30) / 0.23 | 0.944 / 0.534 |
| d | 1/2/3/5 / 0.372 / 0.25 / - (0) / - | 1/2/5 / 0.537 / 0.333 / 0.334 (30) / 2.64 | 0.927 / 0.532 |
| e | 1/2/3/5 / 0.365 / 0.25 / - (1) / - | 1/2/5 / 0.443 / 0.333 / 0.341 (17) / 1.30 | 0.669 / 0.509 |
| i | 1/2/3/5 / 0.412 / 0.25 / - (0) / - | 1/2 / 0.589 / 0.5 / 0.520 (30) / 1.02 | 0.921 / 0.479 |
| k | 1/2/3/5 / 0.443 / 0.25 / - (0) / - | 1/2 / 0.585 / 0.5 / 0.489 (30) / 1.50 | 0.997 / 0.532 |
| l | 1/2/3/5 / 0.343 / 0.25 / - (2) / - | 1/2/5 / 0.488 / 0.333 / 0.357 (12) / 1.70 | 0.968 / 0.526 |
| ch | 1/2/3/5 / 0.388 / 0.25 / - (0) / - | 1/2/5 / 0.462 / 0.333 / 0.314 (11) / 1.76 | 0.877 / 0.652 |
| ckh | 1/2 / 0.726 / 0.5 / 0.487 (30) / **3.11** | 1/2 / 0.774 / 0.5 / 0.509 (30) / **3.81** | 0.901 / 0.506 |
| cth | 1/2 / 0.962 / 0.5 / 0.500 (30) / **5.43** | - | 0.955 / 0.496 |
| sh | 1/2/3 / 0.511 / 0.333 / 0.330 (11) / 2.46 | 1/2 / 0.798 / 0.5 / 0.483 (30) / **4.39** | 0.836 / 0.429 |
| m | 1/2 / 0.650 / 0.5 / 0.507 (30) / 1.25 | - | 0.865 / 0.588 |
| n | 1/2/3/5 / 0.404 / 0.25 / - (2) / - | 1/2 / 0.649 / 0.5 / 0.501 (30) / 2.07 | 0.801 / 0.484 |
| o | 1/2/3/5 / 0.324 / 0.25 / - (2) / - | 1/2/5 / 0.413 / 0.333 / 0.358 (11) / 0.49 | 0.951 / 0.442 |
| p | 1/2 / 0.821 / 0.5 / 0.479 (30) / **3.62** | 1/2 / 0.866 / 0.5 / 0.502 (30) / **4.43** | 0.988 / 0.606 |
| q | 1/2/3 / 0.576 / 0.333 / 0.428 (3) / - | 1/2 / 0.674 / 0.5 / 0.478 (30) / **3.05** | 0.875 / 0.522 |
| r | 1/2/3 / 0.438 / 0.333 / 0.320 (3) / - | 1/2 / 0.717 / 0.5 / 0.472 (30) / 2.90 | 0.980 / 0.445 |
| s | 1/2/3 / 0.664 / 0.333 / - (2) / - | 1/2 / 0.737 / 0.5 / 0.495 (30) / 2.61 | 0.979 / 0.411 |
| t | 1/2/3/5 / 0.418 / 0.25 / - (2) / - | 1/2/5 / 0.430 / 0.333 / 0.340 (15) / 0.96 | 0.990 / 0.438 |
| y | 1/2/3/5 / 0.373 / 0.25 / - (0) / - | 1/2/5 / 0.461 / 0.333 / 0.322 (17) / 2.34 | 0.906 / 0.510 |

Reading (only z values with all 30 null draws; 17 glyphs per scope, so z >= 3.2 is about the Holm 5% line):
- **The scribes differ most in p and the bench gallows.** p (herbal z +4.4, 0.87 vs 0.50), ckh (+3.8), sh (+4.4) and cth (all pages +5.4, hands 1 and 2 only) separate hand 1 from hand 2 with section held fixed. q (+3.05) and r (+2.9) are near the line.
- **The common round glyphs barely differ**: a, o, i, e, l, ch, t, y and k are within about 2 z of the null.
- p is the glyph whose left element is the round-28 flat-bar / hook / loop question. Its master per hand (`sheets/hand_comparison_03.png`) shows hand 3 with a flat-bar-like left arm. So the p form is scribe-linked as well as variable, which bears on round 42 and `flat-bar-vs-hook-gallows`. This is descriptive: the test says the forms differ by hand, not why.
- On all pages with four hands, the accuracies (0.32 to 0.44 vs chance 0.25) mostly have no usable null. Hands 3 and 5 sit on only 2 to 3 pages, so permuted labels rarely give all four hands enough crops, and hand there is also page and section. These cells are not interpreted.

Numbers: `results95/font_v3/hand_test.json`. Sheets: `sheets/hand_comparison_*.png`.

## 6. Local vision model second opinion (not Claude)

- **Model**: bonsai-9b-ternary with its vision projector on a CPU-only local llama.cpp server (`-ngl 0`). It uses no GPU memory.
- **Sampling**: temperature 0.3, top-p 0.8, thinking off.
- **Task**: per master, panel A is the master and panel B is 8 of its 12 best real crops in random order. The answer is JSON: same symbol?, missing strokes, extra strokes, rating 1-5. Three runs per item with three prompt wordings and reshuffled crops.
- **Controls** (6 glyphs x 3 runs each): **damaged** = the master with a band holding about 30% of its ink erased, which must be flagged "missing"; **wrong** = the master next to crops of a different glyph, which must be rated low.
- **Status**: the shared machine was at load average about 90 during this round, and one answer took 7.5 minutes (450 s). The run (318 answers: controls first, then the 23 unified masters, then 71 hand masters) is resumable and still running. Results go to `results95/font_v3/local_model_review.json` with a flagged-glyph sheet, in a follow-up commit, and they feed the vote pack's `vlm_review` field.
- The model's flags count as evidence only if both controls pass (gate: at least 70% of damaged masters flagged, and at least 70% of wrong pairs rated <= 2.5).

## 7. The project owner's vote (human rating) and freezing

The workshop's **Rate glyphs** screen (workshop `bb640894`) shows every candidate master next to its real crops (with tap-to-open-the-folio boxes) and the v2 glyph, for an up/down vote. `scripts95/955_vote_pack.py`:
- `pack` writes `vote_pack.json`;
- `publish` PUTs 178 candidates (91 unified, Hand 1 24, Hand 2 23, Hand 3 21, Hand 5 19) to `font-candidates/v3:<family>:<glyph>`, version "1";
- `collect` reads the latest vote per glyph into `votes.json`. A +1 locks a master. A -1 sends it back: an up-voted alternate wins, else the v2 shape, else a re-cut from the next-best crops, republished as version "2".

v3 is **not frozen** while any core glyph (unified base letter or bench) is unrated, unless the project owner says so. The release notes of the frozen font will say the masters were human-rated, with the outcome per glyph in the build log.

## 8. Flagged for the project owner's eye

`results95/font_v3/flagged.json`, `sheets/flagged_*.png`, 112 entries:
- **14 v3 masters**: the 8 soft masters (not used); p and para_t (strokes added by the fix); g, q and t_hook (soft but used, IoU 0.48 to 0.50); and ckh hand 1 (coverage 0.945 before the fix).
- **58 shapes kept from v2**: single or few crops, so no completeness check is possible.
- **40 untraced placeholders**: numbered boxes. Six of them are attested at least twice in ZL: @146, @167, @168, @178, @197, @240.

Specific things to look at:
- **q**: the master carries a small stub at the right end of the bar. This is the start of the following o: q is almost always written joined to o. The hand-3 q master has the o fused on. It needs a re-cut, and the vote is the place to say so.
- **h**: it is derived (the right half of ch) and looks it.
- **the 40 untraced codes**: no second pass found usable crops beyond round 35's boxes, which round 30 rejected by eye. They stay placeholders and are the extended set's biggest gap.

## 9. Licence and provenance

- Licence: SIL Open Font License 1.1 (`results95/font_v3/OFL.txt`), no Reserved Font Name. The copyright and licence are also in each font's name table.
- Images: every traced outline comes from the Beinecke Rare Book & Manuscript Library's open-access images of MS 408. Yale's open access policy (guides.library.yale.edu/openaccess) says "Open access digital images may be used by anyone for any purpose" for public-domain works, and the Beinecke asks to be cited as the source.
- Credit line: Beinecke Rare Book & Manuscript Library, Yale University, MS 408.
- The family name "Voynich Workshop" is the project's own; it is not anyone's trademark.

## 10. Files

- **Fonts**: `results95/font_v3/fonts/<family>/<family>.otf / .ttf / .woff2`, plus `_dashboard.ttf`, which also carries the round-22 cluster glyphs at U+E000-E077, and `features.fea`. The families are VoynichWorkshop and VoynichWorkshop-Hand1 to Hand5.
- **Glyph SVGs** (Symbol Lab): `results95/font_v3/glyphs/<family>/` with index.json / manifest.json.
- **Tables**: `mapping.json`, `masters.json`, `hand_test.json`, `spacing.json`, `build_report.json`, `fallbacks.json`, `flagged.json`, `vote_pack.json`; `README.md` (mapping table, prior art).
- **Sheets**: `sheets/specimen.png` (alphabet, alternates, odd glyphs, f1r lines 1-5 and f54r line 11 in all six families), `master_vs_crops_*.png`, `hand_comparison_*.png`, `v2_vs_v3_*.png`, `flagged_*.png`.
- **Scripts**: `scripts95/common95.py`, `951_masters.py`, `952_build_fonts.py`, `953_sheets.py`, `954_local_review.py`, `955_vote_pack.py`, `kk_eva_codepoints.json`.
- **Intermediates** (git-ignored, rebuild with 951): `results95/work/`.
- v2 (`results30/v2/`) and v1 (`results30/`) are unchanged and stay available.
- **Dashboard**: the sync prefers the v3 unified dashboard font for the EVA layer, and adds six Symbol Lab sets ("Voynich glyphs v3 (unified)", "... Hand 1-5") ahead of the v2 and v1 sets (workshop branch commit).
- The workshop has one font slot per manuscript, so there is no font picker. The six families are installable files and Symbol Lab sets; a picker is a workshop feature, filed as issue #397.
