| font | before PASS | before FIX | EYE (too few clean instances) | EMPTY | after PASS | after FIX |
|---|---|---|---|---|---|---|
| VoynichWorkshop | 14 | 18 | 98 | 0 | 24 | 8 |
| VoynichWorkshop-Hand1 | 7 | 25 | 98 | 0 | 18 | 11 |
| VoynichWorkshop-Hand2 | 10 | 19 | 101 | 0 | 15 | 14 |
| VoynichWorkshop-Hand3 | 10 | 21 | 99 | 0 | 20 | 8 |
| VoynichWorkshop-Hand4 | 10 | 22 | 98 | 0 | 20 | 12 |
| VoynichWorkshop-Hand5 | 7 | 21 | 102 | 0 | 19 | 9 |
| VoynichBest | 12 | 20 | 92 | 6 | - | - |
| VoynichWriter1 | 8 | 13 | 1 | 108 | - | - |
| VoynichWriter2 | 10 | 8 | 1 | 111 | - | - |
| VoynichWriter3 | 10 | 5 | 2 | 113 | - | - |
| VoynichWriter4 | 9 | 21 | 91 | 9 | - | - |
| VoynichWriter5 | 7 | 3 | 1 | 119 | - | - |

## Still FIX after v4 (per family)

- VoynichWorkshop: g, h, lig_cfh, lig_cph, lig_cth, p_flatbar, starter.p, t_hook
- VoynichWorkshop-Hand1: e, g, h, lig_cfh, lig_cph, lig_cth, lig_sh, m, p_mixed, q, starter.p
- VoynichWorkshop-Hand2: c, d, g, h, lig_cfh, lig_cph, lig_cth, lig_sh, m, p, p_hook, p_mixed, q, starter.p
- VoynichWorkshop-Hand3: g, h, l, lig_cfh, lig_cph, q, starter.p, t
- VoynichWorkshop-Hand4: g, h, lig_cfh, lig_cph, lig_cth, p_flatbar, p_hook, p_mixed, q, starter.p, t_flatbar, t_hook
- VoynichWorkshop-Hand5: g, h, lig_cfh, lig_cph, lig_cth, lig_sh, p, q, s

## Kept v3 by eye review (reasons)

- `d`: after-QA on all instances: the Hand 2 retrace is not better than v3 (coverage 0.925 vs 0.927, shape lower); v3 kept
- `f_flatbar`: retrace speckled at the flat bar
- `g`: 12 clean g instances plus MERGED ones; the retrace drifts to a d-like figure-8, not the g of the instance sheet
- `h`: h has 3 clean standalone instances (h is written inside ch / sh); the pool is mostly mislocated boxes and the retrace is not an h
- `k`: retrace adds a closed box between the stems that the instances do not show
- `lig_cfh`: cfh pool is small and mostly MERGED; the retrace is speckled and the f-loop is not legible
- `lig_cph`: cph retrace is speckled at the bench (few clean instances); v3 kept
- `lig_cth`: retrace noisy on the left bench
- `lig_sh`: the plume over sh is drawn detached or as a blob in the retrace; the consensus does not hold the plume stroke cleanly enough to trace it
- `m`: retrace drawn as a blob at the join
- `p`: top loop speckled
- `p_flatbar`: retrace speckled at the flat bar; Hand 3 retrace also speckled (kept v3)
- `p_hook`: loops drawn too heavy / closed
- `patch`: stroke patches rejected by eye: on cph / cfh the added consensus strokes fill the bench into a blob (thin pools, mostly MERGED); on starter.p the paragraph pool adds legs of neighbouring glyphs; Hand 1 sh patch closes the plume into a ring; Hand 1 m and Hand 2 p patches add blobs; Hand 3 / Hand 4 p_flatbar stay speckled
- `q`: every q instance box holds the o that follows it (qo); the q crossbar is joined to the o, so the consensus and the retrace draw 'qo' (even with the neighbour-drop filter) and the consensus 'loop' the QA reports as unclosed is the o's; v3 q kept
- `s`: retrace collapsed to a small blob
- `starter.p`: the retrace loses or garbles the paragraph roof (few paragraph-initial instances)
- `t`: after-QA on all instances: the Hand 4 retrace covers less than v3 (0.867 vs 0.963); v3 kept
- `t_hook`: nearest-form split leaves a mixed pool; the retrace compresses the stems

## Blank slots (placeholder boxes, not filled: #506 says fill through the dashboard voting system)

- `u`: 0 clean instances; the 5 located ones are labelled AMBIGUOUS / INTRUSION / DAMAGED and none holds a u by eye
- `z`: 1 clean instance (f58r:24), crop too small to verify; the other (f17r:7) is AMBIGUOUS
- `@211`: f72r2:32, hand-4 zodiac ring text: line not in the line map, no located instance
- `@212`: f72r3:26, hand-4 zodiac ring text: line not in the line map, no located instance
- `@213`: fRos:33, rosettes ring text: line not in the line map, no located instance
- `@214`: fRos:134, rosettes ring text: line not in the line map, no located instance
- `w`: does not occur in the transcription (placeholder kept for the EVA alphabet)
