> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 43: ring-text matching between wheels (#182) and zodiac month-name offsets (#124)

Preregistration: `scripts43/PREREG43_RINGS_MONTHS.md` (written before any measurement). Scripts `scripts43/430_rings.py`, `431_controls.py`, `432_months.py`, plus two disclosed sensitivity scripts `433_groupnull.py`, `434_r2rare.py`. Results in `results43/`. No meaning is assigned to any word.

## Verdict

**A. Rings.** No ring of one wheel carries a copy, a reversal or a cyclic shift of a ring of another wheel. The longest exact run shared by two rings of different wheels is 2 words (null mean 2.1); no word trigram is shared; the reversed-ring maximum is also 2; the best equal-length positional match (any shift, either direction) is 3 words. Rare words and one-glyph variants are shared between wheels *less* often than a pooled word shuffle predicts (rings are internally clustered), not more. Word bigram types shared between wheels are in excess (41 vs 24.3, p 0.001), but they are short-word adjacencies (ar al, oteos aiin, otar ar) spread over many pairs, not runs, and appear mostly between zodiac wheels; this is the ordinary local word order of the book, not a link between particular wheels (no control against non-ring lines was run; see Limits). Folio recto/verso pairs share rare words slightly more than chance (72 vs 60.5, p 0.07, not significant). Ring openers: zodiac rings open with `ot`/`ok` words 27 of 36 times against 12.4 expected from the rings' own words (p 0.0001; modal opener `ot`, 21 vs 8.3). The non-zodiac wheels show the same direction, 20 of 43 against 11.9 (p 0.0055, just misses the preregistered 0.005; modal `ok` 12 vs 7.3, p 0.018). Ring-final words show no such excess in either group. Nothing in the other wheels is an "opposite writing" to f57v and none of the empty bands has text to compare. The f57v letter ring has no counterpart elsewhere (the only other 5+ single-letter run in the book is `o l o r o l` on f102v2, a different order).

**B. Months.** For all 10 written month names the sign-to-month ordinal offset is the same: month number = sign number + 3 (Aries 1 -> April, Pisces 12 -> March). Relative to the month in which the sun *enters* the sign (Aries = March, the calendar-page habit) the offset is a constant +1. Under the month in which the sun *leaves* the sign it is 0 for all 10, in both the Julian calendar of c.1404-1438 (Aries 11 March to 10 April) and the Gregorian one. "Month holding most of the sign's days" gives 0 only under Gregorian dating (Aries 20 March to 19 April); under Julian dating it gives March, offset +1. So the annotator follows "the month the sign ends in" (the sun's leaving month); a "most days" rule would fit only with modern dates, an anachronism for a 15th-century hand. The days cannot separate "ends in" from "Gregorian majority": for every sign the boundary falls mid-month, so every rule gives a constant offset. Dialect: Northern French forms (jong, aberil as averil, augst) per Sauvaget and Zandbergen; the mixture of `augst` and `octembre` has no exact parallel.

## The project owner's words (verbatim, issue #182)

> [project hypothesis, see Research Questions in the ledger]

## Part A

### Data

`data/eva_words.jsonl`, `line_type == circle`: one ZL line = one ring; 79 rings of at least 5 words on 27 wheels (2,284 words), the two single-letter rings of f57v (`f57v:3`, `f57v:5`) excluded from the primary set and included in a sensitivity run (81 rings, 2,387 words). Radius lines (spokes) on 11 wheels, 354 words, as a secondary set. Null: pool the words, permute, re-deal into rings of the original lengths, 2,000 shuffles (seed 43; 500 for the letter-ring run). Rare = not among the 30 most frequent ring words. Unit edit distance on EVA glyph units.

### Controls (`results43/controls.json`)

| control | result | pass |
|---|---|---|
| Plant a 6-word run from one ring into a ring of another wheel (20 plants) | Lmax = 6 in 20/20, p < 0.005 in 20/20 | yes |
| Same run reversed | RvMax >= 6 in 20/20 (one 7) | yes |
| Plant `otedy`/`okal` as opener of all 43 non-zodiac rings | 43 vs null mean 12.6, p 0.0002 | yes |
| 100 shuffled replicates scored against 300 shuffles, share with p < 0.01 | S1 0.01, R2 0.00, RvMax 0.00 | yes (limit 0.03) |

The tests can see a 6-word shared or reversed run and a planted opener preference; the real data have none of the former.

### Results, primary set (2,000 shuffles)

| statistic | observed | null mean (sd) | z | p (one-sided, >=) |
|---|---|---|---|---|
| S1 rare word types shared by wheel pairs | 929 | 1102.8 (32.7) | -5.31 | 1.00 (below null) |
| S2 one-glyph variant type pairs across wheels | 1579 | 1603.6 (6.4) | -3.87 | 1.00 (below null) |
| S3 word bigram types in 2+ wheels (R2) | 41 | 24.3 (4.4) | 3.82 | 0.001 |
| word trigram types in 2+ wheels (R3) | 0 | 0.10 (0.31) | -0.32 | 1.00 |
| S3 longest run shared by rings of different wheels (Lmax) | 2 | 2.11 (0.31) | -0.35 | 1.00 |
| S4 reversed-ring run maximum (RvMax) | 2 | 2.10 (0.30) | -0.33 | 1.00 |
| S4 ring pairs with reversed run >= 3 | 0 | 0.10 | -0.32 | 1.00 |
| S4 equal-length positional matches (max, any shift/direction) | 3 | 3.18 (0.40) | -0.45 | 0.997 |
| folio recto/verso pairs, shared rare types (25 pairs) | 72 | 60.5 (7.4) | 1.55 | 0.068 |
| max over wheel pairs of z of shared rare types | 3.51 | 3.81 (0.85) | -0.35 | 0.60 |

Strongest single wheel pairs (shared rare types, null mean): f68r3-f70v1 5 (1.4), f67r1-f68r3 7 (2.5), f68r2-f68v3 3 (0.7), f68r1-f68r2 1 (0.07); none beats the family-wise max-z null (p 0.60). S1 and S2 below the null have a plain reason: words repeat within a ring (and within a section), so a pooled shuffle spreads them over more wheels than the real rings do; a within-group (zodiac / non-zodiac) shuffle gives the same deficit (S1 929 vs 1080.6, S2 1579 vs 1603.6, `results43/groupnull.json`). These two tests therefore have no power for a weak link and show nothing for a strong one.

**The bigram excess (R2).** The 41 shared bigram types: 24 have both words in the top-30 ring words (null 16.3, p 0.032), 17 contain a rare word (null 8.1, p 0.005), 2 have two rare words (null 0.7, p 0.16) (`results43/r2split.json`, 1,000 shuffles). Within-group shuffles do not remove it (24.1, p 0.001). Examples: `oteos aiin` in f70v2, f72r1, f72r2, f72r3; `s ar` in f68v3, f72r3, f72v1, fRos; `otar ar` in f70r1, f70r2, f72v1; `oteey dair` f68v1/f70v2; `okal okal` f57v/fRos. These look like word-order regularities of the writing system that any two stretches of text would show against a bag-of-words shuffle, plus zodiac rings sharing the `ote-` family. It is a shuffle null that cannot tell "ordinary adjacency" from "copying between wheels"; no run of 3 exists, so there is no copying signal at the strength the positive control detects.

Sensitivity with the f57v letter rings included: one trigram (`o r a`, f57v/fRos), Lmax 3 (p 0.13), RvMax 2, everything else as above; not significant. Spokes (Ri/Ro, `results43/rings_main.json`): 354 words on 11 wheels, no statistic below p 0.09; the largest pair z (f69v and f70r1, 2 shared words) rests on two words.

### Ring openers and closers (10,000 draws, one word drawn from each ring for the null)

| group | rings | first word is `ot`/`ok` | null mean (sd) | p | modal first-two-glyph opener | null modal count |
|---|---|---|---|---|---|---|
| zodiac wheels (f70v-f73v) | 36 | 27 | 12.4 (2.8) | 0.0001 | `ot` 21 | 8.3 (p 0.0001) |
| non-zodiac wheels | 43 | 20 | 11.9 (2.8) | 0.0055 | `ok` 12 | 7.3 (p 0.018) |
| zodiac, last word | 36 | 10 | 12.4 | 0.84 | `ot` 5 | 8.3 (p 0.99) |
| non-zodiac, last word | 43 | 7 | 11.9 | 0.98 | `ot` 4 | 7.3 (p 1.0) |

The zodiac star-label sequences (`&Lz`) start with `ot`-type words on f70v1, f70v2, f71r, f73r only (first labels: otalchy, otalalg, oteos, char, oshodady, ofchdamy, olkalaiin, oeeoty, oeedey, ocham, otaly, okol): 4 of 12 `ot`, 1 of 12 `ok`, so the label rings do not show the ring-text opener rule. Non-zodiac openers beginning `ok`/`ot`: f68r1, f68r2 (twice), f68v3 (twice), f69r small rings, f67r1 ring 3, f70r1, f70r2, f86v4, several fRos rings. The opener effect is specific to the start of the ring, not the end. Whether it reflects a ring-start habit or the general line-initial vocabulary of the book was not tested (no control against the first words of ordinary paragraph lines); it passes only for the zodiac group.

### Empty rings and puzzle pieces

Round 39 found only f57v with empty ruled bands (3 bands of ink fraction 0.0004-0.0016); an empty band has no text to match, so this round can only say that no other wheel has a transcribed ring that continues or complements the four f57v bands. f57v ring 3 (`o l d r v x k m f @169;v t r @170; @171; y c @172;` repeated four times with f->p at the later repeats) and ring 5 (`o v l r m aiin d @170; c f s y l k x l r @171; ...`) were searched for in all text: the only other run of 5 or more consecutive single-letter words anywhere is `o l o r o l` (f102v2, line 19). No match. This repeats the round 40 result for the ring alone.

## Part B

### Data

Written names (Zandbergen's table, `docs/history/sources/voynich_nu/writing.txt`, `data24/later_writings.json`): Pisces mars; Aries aberil (f70v1, f71r); Taurus may (f71v, f72r1); Gemini jong; Cancer iollet; Leo augst; Virgo septe(m)b(r); Libra octe(m)bre; Scorpio nove(m)bre; Sagittarius decebre. Capricorn and Aquarius (January, February) are missing (f74 lost). The month names are not in the EVA transcription.

### Method

Apparent solar longitude from Meeus's low-precision series (accuracy about 0.01 degree), sign ingress by Newton iteration for 1404, 1420 and 1438 (the vellum range); dates converted to the Julian calendar and to proleptic Gregorian for comparison. The Julian vernal equinox in 1420 comes out 11.75 March (Julian), the standard figure for the 15th century. Offsets are identical for the three years (`results43/months.json`, field `stable_across_1404_1438`).

### Sign ingress, 1420 (Julian) and days per month

| sign | Julian start | days in start month / next | rule: starts in | ends in | most days (Julian) | most days (Gregorian) |
|---|---|---|---|---|---|---|
| Aries | 11 Mar | 20.2 / 10.4 | Mar | Apr | Mar | Apr |
| Taurus | 11 Apr | 19.6 / 11.5 | Apr | May | Apr | May |
| Gemini | 12 May | 19.5 / 11.9 | May | Jun | May | Jun |
| Cancer | 13 Jun | 18.1 / 13.4 | Jun | Jul | Jun | Jul |
| Leo | 14 Jul | 17.6 / 13.6 | Jul | Aug | Jul | Aug |
| Virgo | 14 Aug | 17.4 / 13.3 | Aug | Sep | Aug | Sep |
| Libra | 14 Sep | 16.7 / 13.5 | Sep | Oct | Sep | Oct |
| Scorpio | 14 Oct | 17.5 / 12.3 | Oct | Nov | Oct | Nov |
| Sagittarius | 13 Nov | 17.7 / 11.8 | Nov | Dec | Nov | Dec |
| Pisces | 10 Feb 1421 | 19.1 / 11.0 | Feb | Mar | Feb | Mar |

(Gregorian ingress is about 9 days later: Aries 20 March.)

### Offsets (written month minus rule month, in months, 10 signs)

| rule | offsets | constant? |
|---|---|---|
| Julian, month the sign starts in | +1 for all 10 | yes (+1) |
| Julian, month the sign ends in | 0 for all 10 | yes (0) |
| Julian, month with most of the sign's days | +1 for all 10 | yes (+1) |
| Gregorian, starts in | +1 for all 10 | yes (+1) |
| Gregorian, ends in | 0 for all 10 | yes (0) |
| Gregorian, most days | 0 for all 10 | yes (0) |
| nominal 30-degree schema, sign in its entry month (Aries = March) | +1 for all 10 | yes (+1) |
| nominal schema, sign in the month it ends (Aries = April) | 0 for all 10 | yes (0) |

Reading. The written names follow sign order exactly (10 of 10 at a single shift), so the annotator ran one rule, not a per-sign choice. That rule is "the sign is paired with the month in which the sun leaves it": the repository's physical-evidence summary (`docs/history/physical-evidence.md` 9.1, grade [S]) attributes the same statement to Zandbergen ("Pisces with March, a known medieval convention"); I did not find that sentence in the local copy of writing.txt, so it stays attributed to that summary. Medieval calendar pages, by contrast, show a sign in the month the sun enters it (the March page of Books of Hours carries Aries; e.g. the Belles Heures March page, Metropolitan Museum Cloisters blog, "Marching Out", 2009-03-06, found by search and not opened in full), which would put aberil on Pisces and mars on Aries no matter the date reckoning; the annotator is one month later than that habit. The result supports the annotator using a "sun leaves" or end-of-sign scheme, or the Gregorian majority rule; it does not distinguish them, because every sign's boundary lies mid-month so any rule gives a constant offset. Which medieval almanacs paired signs with months in which way was not surveyed beyond the above (not verified from primary almanac sources); a survey of dated almanacs would be needed to say whether this rule is typical of northern French usage.

### Dialect notes (the sources' claims, not tested here)

- Zandbergen (voynich.nu, writing page): language "certainly a Romance language or dialect", argued Northern French; very similar month names on a Northern French astrolabe (his ref. 16; D. King 2001 per the repository summary).
- Sauvaget, "About month names" (voynichanalysis.wordpress.com, 2012-03-25, read for this round): `jong` for June as a French form; parallels `joing` in a 1256 Anglo-Norman poem (Rauf de Lenham), a 1338 Flemish document, `jung` in a 1404 French text of Henry IV, `jong` on a French astrolabe of about 1305. `aberil`: supported by `averil` in the 1256 poem; a 2017 comment ([removed]) adds Swiss German `aberil` from Glarus and `aberile` in nearby regions. `augst`: in the 1256 poem and the 2017 comments. `iollet`: Sauvaget had not found a match as spelled, only known `juillet` variants. Sauvaget (2017): he has not found a genuine text with both `augst` and `octembre`, "a bit strange". His 2012 conclusion: normal variants of French, probably written north of Paris.
- Upper-German influence on `aberil`/`augst` is raised in the same 2017 comment; the repository summary grades Northern French as the best-supported statement, not settled. Dating of the hand is unknown; nothing here dates it.

## Limits

- The ring shuffle null pools words across rings and wheels, so it cannot separate local word-order regularity from copying; S1 and S2 sit below the null and are uninformative about weak links. The planted-run controls show 6-word runs (not shorter ones, not 2-word fragments) would be seen.
- Ring boundaries are the transcription's lines; ring start (which word is first) is a transcriber choice for a circular text and may not be the scribe's start. The opener result depends on that choice, and was not checked against ordinary line-initial words.
- Wheels with no circle text (f67v1, f67v2: spokes only) and faint/unfitted rings are limited to what the transcription holds. Zodiac star labels were not used as rings.
- Eye-based matching ("opposite" in the sense of mirrored drawing, not text) is not tested.
- Months: dates are computed, the convention reading rests on one sentence from a repository summary and one search-found blog page; no primary almanac was read. The two-month gap (Capricorn, Aquarius) is not tested.
- Deviations from the prereg: `433_groupnull.py` and `434_r2rare.py` were added after seeing the R2 excess; their results are sensitivity analyses, not preregistered tests.
