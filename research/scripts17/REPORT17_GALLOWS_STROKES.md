> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 17: the extended top strokes of paragraph-initial gallows (issue #96)

**The project owner's words (verbatim):** [project hypothesis, see Research Questions in the ledger]

**Short answer.** On the paragraphs I could map reliably, the stroke does not end over the first symbol of the next word: 1 hit in 44, which is at or below both chance levels. The pre-registered test fails. The length is not predicted by anything I measured except which gallows it is: `p` and `f` stretch, `t` and `k` do not. That reads as scribal flourish, with one large caveat: only 44 of 713 paragraph starts were usable, and only 14 of those have a stroke longer than one line height.

Code: `scripts17/` (package `gallows17/`, stages `170`-`179`, `run_all.sh`). Numbers: `results17/*.json`. Example crops: `results17/examples/` (29 images, `index.json`). CPU only, 4 worker processes. No word is given a meaning anywhere.

## 1. Criteria (written first) and one amendment

`results17/criteria.json` was written by `170_criteria.py` before any endpoint was scored.

| Item | Criterion |
|---|---|
| Hit | right endpoint x inside the ink extent of the next word's first written symbol, +-6 px at full Yale resolution (about 0.08 line heights) |
| Null (a) | endpoint uniform between (leg + shortest observed length) and the end of the line |
| Null (b) | lengths, in line heights, swapped between paragraphs and re-applied from each paragraph's own leg |
| Verdict | PASS if the hit rate beats both nulls at one-sided p < 0.01 (10,000 permutations); FAIL if it does not beat both at p < 0.05 |
| Deciding set | strokes of at least 1.0 line height if there are 15 or more, otherwise all traced strokes |
| Positive control | found in >= 80% of trials and >= 80% of found endpoints within 6 px; aligned set passes the verdict rule, random set does not |

**Amendment** (`results17/criteria_amendment_1.json`), made after the first control run and before any real endpoint was scored. The word-order check as first written accepted 48% of paragraph-start crops when paired with a random other line's words. I tightened it: the image word-blob count must equal the transcription word count, and the first three blob widths must be within a factor 1.3 of what their glyph counts predict. With that rule a random wrong line is accepted 4.6% of the time. The hit rule, tolerance, nulls and verdict rule did not change.

## 2. Method

1. **Line mapping** (`pagegeom.py`). Round 16's line detector, on pages whose transcription lines are all paragraph text. A page is used if the row count equals the line count. Round 16 used one detector setting (71 pages). I also accept a page under another setting, but only if image word-blob counts rank with transcription word counts across its lines (Spearman >= 0.5, and better than either one-line shift): 19 more pages. An alignment by line widths was tried and dropped; on dense pages it mapped the wrong lines.
2. **Ink** (`measure.py`). Full-resolution deskewed darkness (grey closing), thresholded per line.
3. **Words** (`words.py`). Empty stretches of the x-height band split word blobs. Five gap widths are tried; the first that passes the word-order check is used.
4. **Stroke** (`stroke.py`). The top structure of the first gallows of word 1: connected ink above the x-height band that comes down into the gallows, continued across short breaks. Length = rightmost ink minus the leg. This covers ordinary loops, long single strokes and stretched closed loops with one definition. A stemless structure is accepted when the stem is too faint to threshold (f20v is one).
5. **Line above.** Where writing lies above the stroke's path, the trace only looks below that writing (72 of 170 traced paragraph starts). The control shows what that costs.

## 3. Positive control

Synthetic stem + overline (plain line, stretched loop, or hooked end) painted into real line crops at 60-100% of the line's own ink darkness, with parchment-level noise. 85 host lines, two regimes: **free** (everything above the line erased, as on a first line) and **busy** (the real line above left in place).

| Set | Regime | Found | Endpoint within 6 px | Hit rate | Null (a) | Null (b) | Verdict rule |
|---|---|---|---|---|---|---|---|
| ends on next word's first glyph | free | 98% | 79.5% | 93% | 8% | 31% | PASS (p 0.0005 both) |
| random lengths | free | 100% | 67% | 10% | 7% | 13% | FAIL (p 0.22, 0.82) |
| ends on next word's first glyph | busy | 98% | 31% | 47% | 7% | 17% | PASS (p 0.0005 both) |
| random lengths | busy | 96% | 42% | 12% | 7% | 12% | FAIL (p 0.10, 0.63) |

- **Endpoint criterion: FAIL in both regimes** (79.5% against the 80% bar in free space; 31% under writing). Under writing, strokes higher than 0.72 line heights are cut off: 19% within tolerance, against 63% for lower ones.
- **Span test: PASS in both regimes.** A real word-aligned rule would be detected even with the endpoint errors; random lengths are not flagged.
- Stretched loops are the hardest form in free space (70% within 6 px; plain lines 92%, hooks 80%).

**What this means below:** results on first lines and free space are trustworthy. Results under writing are degraded but would still show an aligned rule at about half strength.

## 4. Usable paragraphs

| Step | Paragraph starts |
|---|---|
| in `voynich_running` | 713 |
| on the 90 mapped pages | 197 |
| first word contains a gallows | 192 |
| top stroke traced | 170 |
| word order mapped (count agrees + width fit) | 46 |
| **usable for the primary test** | **44** |
| of those, stroke >= 1 line height | 14 |
| of those, traced in free space | 23 (7 extended) |

Hands: 23 Hand 1, 13 Hand 2, 8 Hand 3. Sections: 32 herbal, 8 stars, 4 biological. A looser mapping tier (counts differ, first four widths fit) adds 20; it is used only for sensitivity.

## 5. Primary test

| Set | n | Hits | Hit rate | Null (a) | p(a) | Null (b) | p(b) | Verdict |
|---|---|---|---|---|---|---|---|---|
| all traced strokes (deciding set) | 44 | 1 | 2.3% | 4.3% | 0.86 | 6.3% | 0.96 | FAIL |
| extended (>= 1 line height) | 14 | 1 | 7.1% | 3.8% | 0.42 | 14.7% | 0.91 | FAIL |
| free space only | 23 | 1 | 4.3% | 4.3% | 0.64 | 5.6% | 0.77 | FAIL |
| free space, extended | 7 | 1 | 14.3% | 3.8% | 0.24 | 18.2% | 0.81 | FAIL |

**Verdict: FAIL.** The extended set has 14 strokes, one short of the 15 needed to decide, so all 44 decide; both give the same answer.

Sensitivity, none of which changes it: tolerance 0 px (1 hit) or 12 px (2 hits, p(b) 0.89); swaps within hand (p 0.97); both mapping tiers (3 of 64, p(b) 0.78; extended 3 of 22, p(b) 0.66); round-16 pages only (1 of 35); untruncated trace everywhere (2 of 44).

## 6. Where the endpoints land

| Landing | All 44 | Extended 14 | Free space, extended 7 |
|---|---|---|---|
| gallows word, inner glyph | 38 | 9 | 2 |
| gallows word, last glyph | 3 | 2 | 2 |
| next word, first glyph (hit) | 1 | 1 | 1 |
| next word, inner glyph | 1 | 1 | 1 |
| later word, first glyph | 1 | 1 | 1 |

- **Most strokes never leave the gallows word.** 23 of 44 cover no glyph beyond the gallows, 10 cover one more, 11 cover three to eight.
- The one hit is f10v:1, a stretched loop ending over the first symbol of the second word (`hit_f10v_1.jpg`).
- f18r:1 misses by 2 px: its loop ends 8 px past the right edge of the next word's first glyph, against a 6 px tolerance (`miss_extended_f18r_1.jpg`).
- **Validation case f20v paragraph 1 (the project owner's hooked crop).** The detector finds it: a stemless stretched loop, 3.8 line heights long, endpoint at x = 1077 of the deskewed page, over the standing `o`. The controller's read is confirmed. But the transcription reads `faiis.ar.okoy`, so that `o` opens the **third** word, and the pre-registered rule scores a miss. If `faiis` and `ar` are one group, as the project owner reads it, it is a hit.
- Counting the first glyph of any following word (not pre-registered): 2 of 44, null (b) 6.5%, p 0.83.
- Post hoc, a wider "word-boundary zone" (last glyph of a word to first glyph of the next): 4 of the 7 clean extended strokes, against 46% expected from swapped lengths, p 0.39. No lead there.

## 7. Which gallows extend, and who does it

All 162 cleanly traced paragraph starts (no word mapping needed):

| Gallows | n | Median length (line heights) | Share >= 1 |
|---|---|---|---|
| `p` | 77 | 1.34 | 71% |
| `f` | 9 | 1.31 | 67% |
| `t` | 49 | 0.59 | 16% |
| `k` | 27 | 0.55 | 19% |

- **Only `p` and `f` stretch.** Every span of three or more glyphs in the mapped set belongs to a `p` or `f`. The `t`/`k` cases over 1.0 are mostly trace contamination (see caveats).
- On mapped lines, `p` in a paragraph-initial word has a median top of 1.50 line heights, against 1.08 line-initially and 0.83 mid-line. `t` and `k` are not longer at paragraph starts (0.51 and 0.52, against 0.71 and 0.62 mid-line).
- Under writing, paragraph-start tops are longer than other line-start tops (median 0.81 against 0.68, p 0.008).
- Hands: median 0.72 (Hand 1, 38% extended), 1.02 (Hand 2, 56%), 1.13 (Hand 3, 56%). Sections: herbal 0.79, stars 1.13, biological 1.76 (15 of 17 extended). The mix of `p` against `t`/`k` differs between them, so this is not a clean hand effect.
- Primary hits by hand: 1 of 23, 0 of 13, 0 of 8. The rule holds in no hand or section.
- Angle: median 6.6 degrees rising, interquartile range 0.9 to 21; unreliable on short loops.

## 8. Length model: style against content

Grouped by page, 20 repeats of 5-fold cross-validation, ridge and random forest. Target: length in line heights.

| Sample | Median only | Gallows type | Style | Style + content | Content against style |
|---|---|---|---|---|---|
| A: 162 traced starts, transcription content | 0.83 | 0.87 / 0.84 | 0.86 / 0.85 | 0.87 / 0.89 | +0.8% (CI -0.7 to +2.2) / +4.5% |
| B: 64 mapped starts, content incl. word positions | 0.66 | 0.57 / 0.57 | 0.64 / 0.63 | 0.68 / 0.65 | +5.4% (CI -1.1 to +11.9) / +3.6% |

(Mean absolute error; ridge / forest.) Style = gallows type, hand, section, line width, space to the line end, first line, free space above. Content = glyph counts of words 1 and 2, words on the line, paragraph lines and words; in B also the distance from the leg to the next word's first glyph and to the following word boundaries. "Words spanned" itself is derived from the endpoint, so I used the positions it would be derived from.

**Verdict: content does not add to style, and style adds almost nothing either.** Only the gallows type helps (B: 13% better than the median). If the stroke ended on the next word, the distance to that word would predict the length exactly; it does not. No single correlate exceeds Spearman 0.2 (line width 0.19, paragraph lines -0.12, glyphs in the gallows word 0.08).

## 9. Scope-marker analysis (the project owner's addition)

**The project owner (verbatim):** [project hypothesis, see Research Questions in the ledger]

Spans are recorded in glyph units in `results17/scope.json` (`spans`): the glyphs under each stroke, the transcription of the spanned segment, and the rest of the word. Control: a synthetic overline ending exactly at a core/ending boundary is recovered to the exact glyph in 92% of free-space trials (54% under writing).

| Test (44 spans) | Observed | Null: lengths swapped | p | Null: uniform length | p |
|---|---|---|---|---|---|
| ends at a word gap or before a frequent ending | 20.5% | 18.2% | 0.40 | 30.9% | 0.96 |
| ends at a word gap | 2.3% | 4.1% | 0.87 | 15.9% | 1.00 |
| ends just before `-aiin -ain -dy -ol -or -ar -y` | 18.2% | 14.1% | 0.26 | 15.0% | 0.34 |
| spanned sequence recurs in another paragraph | 23.8% | 23.5% | 0.57 | 6.2% | 0.003 |
| spanned against unspanned glyph mix (distance) | 0.405 | 0.405 | 0.48 | 0.405 | 0.49 |

- **Boundary: not supported.** Spans end at boundaries no more often than swapped lengths do.
- **Recurrence: not supported.** Spans recur more than random same-line segments (6.8%, p 0.025) only because every span starts at a paragraph-initial gallows. With starts held fixed and lengths swapped, the excess is gone.
- **Composition: no difference.**
- The 14 extended spans alone: 29% end before a frequent ending against 11% expected (p 0.045). Under 20 cases, so descriptive only, and it does not survive in the 22 extended spans of both tiers (18% against 16%, p 0.50).

## 10. End forms and hooks (the project owner's addition)

**The project owner (verbatim):** [project hypothesis, see Research Questions in the ledger]

End form per stroke: plain, upturned, downturned, both (`stroke.end_form`). Of the 44: 16 downturned, 12 upturned, 15 plain, 1 both. Most downturned ends are the ordinary closing of a `t`/`k` loop, not a bracket. Synthetic hooks are recognised as downturned in 24 of 25 free-space trials.

| Hooked ends (17) | Observed | Null: lengths swapped | p |
|---|---|---|---|
| hook drops at a boundary | 17.6% | 15.2% | 0.53 |
| `o` is the glyph just outside | 35% (6) | 38% | 0.73 |

Glyph just outside the hook: `ch` 6 (4.5 expected), `o` 6 (6.4), `sh` 2 (2.1), `y` 2 (0.9), `r` 1. Nothing is enriched; `o` and `ch` are simply the commonest second glyphs. Among extended strokes only one is hooked in the primary set, so the bracket reading cannot be tested here. On f20v itself the hook comes down onto the `o` (the classifier calls that glyph crossed at its top), so by ink the `o` is at the hook, neither clearly inside nor clearly outside.

## 11. Crossing analysis (the project owner's addition)

**The project owner (verbatim):** [project hypothesis, see Research Questions in the ledger]

Each glyph under a stroke is classed above / touched / crossed (`crossing.py`). Control: a synthetic stroke through a later gallows' stems is called crossed in 62% (free) and 72% (busy) of trials and touched in most of the rest; a stroke clear above is never called crossed (0 of 74). **By the 70% bar the classifier fails in free space.** Touched-or-crossed is reliable (97%); the split between the two is not. A stroke through the x-height band cannot be traced at all.

Each paragraph-initial gallows is compared with the standard form of its type on the same page (median of the ordinary gallows there; 1,254 gallows measured).

| 64 mapped paragraph-initial gallows | Count |
|---|---|
| built-in: standard bar and reach | 40 |
| extended beyond 1.5x the page standard | 16 |
| more bars than the standard form | 8 |

- The 8 "more bars" cases are mostly stretched closed loops of `p`, whose two parallel lines count as two bars (f10v:1, f18r:1, f21r:1, f42r:16). They are not extra strokes.
- Glyphs under strokes: within the standard reach 6 above, 7 touched, 4 crossed; beyond it 27 above, 32 touched, 13 crossed.
- **Systematicity: none.** Touched-or-crossed glyphs follow what lies under the strokes (`o` 16 of 21, `ch` 12 of 14, `d` 6 of 12); shuffling glyphs within lines gives p 0.29.
- **Effect:** crossed words are almost all the paragraph-initial word itself, most of them unique on the mapped pages, so there is no uncrossed copy to compare. Descriptive list in `crossing.json` (`effect`).
- The bar count flags 11% of all gallows as having an extra bar. That is too many to be real; this measure has no control and should not be used.

**The project owner's crossed crop** was located by template matching: **f20v, end of line 1** (score 0.97, next page 0.78). The word is transcribed `cphy`. The straight even stroke through both stems is the bench of an ordinary bench gallows, EVA `cph`: built-in, not an added crossing (`owner_crossed-gallows-crop-1_f20v.jpg`). The matcher also puts the hooked crop on f20v (0.95), as the controller read it.

## 12. Split gallows as labelled spans (the project owner's f30v)

**The project owner (verbatim):** [project hypothesis, see Research Questions in the ledger]

ZL has 14 lines with a split-gallows code; 7 have both halves, and 9 begin their line.

| Locus | Reading | Enclosed | Span ends | After the right half |
|---|---|---|---|---|
| f30v.1 | `{c@132;h}s{c@133;h}ain` | `s` | before a frequent ending | `ain` |
| f80r.34 | `{c@132;h}{c@133;h}ey` | nothing | inside a word | `ey` |
| f86v6.13 | `{c@132;h}ol{c@133;h}y` | `ol` | before a frequent ending | `y` |
| f95v1.1 | `{c@132;h}olteedy,{c@133;h}oepaiin` | `olteedy,` | at an uncertain word gap | `oepaiin` |
| f99v.37 | `{c@132;}eol,so{c@133;h}ey` | `eol,so` | inside a word | `ey` |
| f100v.14 | `{c@132;h}dee{c@133;h}y` | `dee` | before a frequent ending | `y` |
| f102r2.16 | `{c@132;h}ol.d{c@133;h}ody` | `ol.d` | inside a word | `ody` |

- **Where the spans end:** 3 of 7 just before a frequent ending, 1 at a word gap, 3 inside a word. In all 7 the text after the right half ends in `y` or `n`, but most words do. Three bridges cross a word gap, so a bridge is not confined to one word. Seven cases is a description, not a test.
- **Detector check: it does not find them.** Five line-initial cases sit on simple page images; none of the four with a traced stroke ends on the right half. On f30v the detected line span starts to the right of the left half, so the trace begins in the wrong place. These pages also fail the line mapping. Three labelled cases are on foldouts, which this round does not read.
- **Corpus encoding.** `voynich_raw` keeps such a word as one unparsed string (`c@132;hsc@133;hain`, `ok=False`, no glyph list). `voynich_all` and `voynich_running` drop it. The next word then leads the line without the paragraph-initial flag. **27 paragraph-initial words are lost this way**, and they are the unusual gallows forms. All 14 split-gallows lines are affected.

## 13. Tall ascenders (the project owner's addition)

**The project owner (verbatim):** [project hypothesis, see Research Questions in the ledger]

- The crop is **f24v, end of line 1** (score 0.96, next page 0.61). ZL reads the word `o,k,o@146;am`: the tall glyph is already coded as a rare character, `@146`.
- Ascender height against the page median for the glyph type, 1,254 gallows: first line of a block +51% (CI 39 to 64), paragraph-initial word +13% (CI 5 to 23), other line-initial word +2%, free space above 0%.
- 60 of the 61 gallows at 1.6x or more are on a first line; 41 of them are mid-line. So tall stems cluster by **position (first line)**, not by paragraph start or word. Only two words repeat among them (`pchor`, `opchedy`, twice each). This fits the charter habit of elongated first-line letters.
- **This is confounded by the method.** Under writing the trace is capped at 0.42 line heights, which is also the standard height. Part of the first-line effect is that cap, and I cannot separate the two here.
- Tone: 24 ascenders are much fainter or darker than their line (below 0.68x or above 1.38x the page's usual ratio); listed in `crossing.json` (`tone.flagged`). Candidates only; tone cannot date a stroke.

## 14. Caveats

- **Small and selected.** 44 of 713 paragraph starts; 14 extended; 7 extended in free space. Herbal pages and Hand 1 dominate. The 27 paragraph starts with rare gallows codes are not in the corpus view at all.
- **The control failed its endpoint bar.** 79.5% within 6 px in free space, 31% under writing. The span test still detects an aligned rule in both, but a weak or partial rule could be missed.
- **Word mapping is the bottleneck.** Gap-based word blobs agree with the transcription on about one line in four. The accepted set still contains an estimated 5% wrongly paired lines.
- **Word division is the transcription's.** f20v shows the risk: the stroke ends on a word-initial `o`, and whether that is the next word depends on one disputed space.
- **Trace contamination.** Stains, paint and the line above can attach to a trace. Strokes in zones with over 12% other ink are set aside, but lengths above about 4 line heights in the unmapped samples (sections 7 and 8, sample A) are mostly artefacts. This is why the median-only model wins in sample A.
- **Unverified examples.** I opened 6 of the 29 example images (f10v hit, f18r, f20v validation, the crossed and tall the project owner crops, f30v), plus earlier debug sheets. The rest are unchecked, and the f30v crop is poorly framed.
- **Not tested:** foldouts, label text, strokes through the x-height band, and anything on the 82 unmapped simple pages.
- `extended-gallows-crop-1.png`, named in the issue, is not in `docs/ideas/img/`.

## 15. Files

| File | Content |
|---|---|
| `results17/criteria.json`, `criteria_amendment_1.json` | pass/fail rules and the one change |
| `results17/measure.json` | every mapped line: blobs, glyph bounds, stroke, gallows forms |
| `results17/positive_control.json` | all control trials and verdicts |
| `results17/primary.json` | primary test, landing classes, sensitivity, per-paragraph table, f20v |
| `results17/secondary.json` | gallows types, hands, sections, length models |
| `results17/scope.json` | glyph-unit spans, boundary, recurrence, hooks |
| `results17/crossing.json` | standard forms, crossings, elongation, tone |
| `results17/split_gallows.json` | ZL split gallows, detector check, corpus encoding |
| `results17/located_crops.json` | folios of the project owner's crops |
| `results17/examples/` | 29 crops with overlays; `index.json` |
| `results17/cache/` | 958 MB of darkness maps, git-ignored |
