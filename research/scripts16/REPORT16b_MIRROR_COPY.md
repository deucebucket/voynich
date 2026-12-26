> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 16b: mirror-master hypothesis (issue #84)

**The project owner's words:** [project hypothesis, see Research Questions in the ledger]

**Short answer.** The pages do not look mirror-written. The lines start flush at the left and run out ragged at the right, horizontal strokes thin toward the right, and the thick-stroke axis is the ordinary one for a right hand writing left to right. Mirrored copies of the same pages are told apart from the originals every time. The earlier version of the idea (MS 408 is the pressed copy) fails the same tests.

Code: `scripts16/169_mirror_master.py`, `scripts16/ghost16/mirror.py`. Numbers: `results16/mirror_master.json`. 167 text pages at full resolution, 4 worker processes. No word is given a meaning.

## What was decided before running

The decision rule was fixed in the script before it ran, but no separate criteria file was written for this issue.

- **Shading axis:** fit stroke width against stroke direction; the thick direction flips from theta to 180 - theta under mirroring. A page is "mirrored" if its axis is nearer the mirror of the book's mean axis than the mean itself.
- **Margins:** raggedness of line starts and line ends; left-to-right writing gives a straight left edge.
- **Taper:** along near-horizontal strokes, does the width fall toward the right.
- **Positive controls:** the same measurements on the left-right mirrored image of 24 random pages, on that mirrored image blurred (sigma 2 px, a crude transfer), and on f116v and its mirror.

## Results

| Measure | Main text (167 pages) | Mirrored control (24 pages) |
|---|---|---|
| Thick-stroke axis | **134 deg**, sd across pages 9.6 deg (5th-95th percentile 119-150) | lands on 180 minus the original, median error 0.01 deg; 24 of 24 classed as mirrored |
| Same, mirrored and blurred | | median error 3.3 deg; 23 of 24 classed as mirrored |
| Width modulation | 22% of mean stroke width (median) | |
| Left edge straighter than right | **84% of pages**; raggedness 6.5 px left, 28.7 px right; z 11.8 | 25% of mirrored pages (sign flips on 92%) |
| Lines falling short | 34% at the right, 15% at the left | |
| Strokes thinner toward the right | **80% of pages**, mean slope -0.0022 per px | mean slope +0.0023 (sign flips) |

Angles are in the usual sense: 0 horizontal, 90 vertical, 135 a backslash. An axis of 134 deg means strokes running down to the right are the thick ones. The mirror image would be 46 deg, 87 deg away, so the two cases are about as far apart as they can be.

**Latin-script control (f116v, 1692 stroke samples, 126 components):** axis 154 deg, bootstrap sd 2.4 deg. That is 20 deg from the main text and 72 deg from the main text's mirror. Mirrored f116v gives 26 deg.

## Reading

1. **Not a pressed copy.** A contact transfer of normal writing would have its shading axis near 46 deg, a straight right margin and strokes thinning to the left. All three are the other way round.
2. **Not a mirror-written master, on the margin and taper evidence.** Lines written right to left start flush at the right. Here 84% of pages are flush at the left, and paragraph-end short lines fall short at the right twice as often as at the left.
3. **Same hand posture as the Latin-script notes.** The main text and f116v share the backslash-thick axis within 20 deg.

## Caveats

1. **Pen angle alone cannot exclude a mirror-writer.** A right-hander writing mirror script keeps the same pen hold, so the axis would not flip. It excludes a transfer and a left-handed mirror hand. The direction evidence comes from margins and taper.
2. **Taper is a proxy for ductus.** It assumes strokes thin toward their end. It was not checked against a hand of known direction other than by mirroring, and darkness shows no matching trend (60% of pages get darker to the right).
3. **No real right-to-left sample.** No right-to-left script image is in the project and I fetched nothing. The right-to-left control is the mirrored Voynich page, which checks the code but is not an independent script.
4. **The Latin control is one page.** f116v has three detected lines and includes a few Voynich-script words. The f1r alphabet column and the zodiac month names were not used, because I had no coordinates for them and did not locate them by hand.
5. **Margins on herbal pages** are ragged on both sides where text wraps around a plant; the 84% includes those pages.
6. The 20 deg gap between the main text and f116v is larger than either uncertainty. It may be a different pen or hand; it does not bear on the mirror question.
7. **Not run:** edge sharpness and spread, stroke layering at crossings, start-of-stroke pooling.
