# Round 86: closure at drawing gaps inside a line (issue #325)

Preregistered in `scripts86/PREREG86_GAP_CLOSURE.md` (PR #347, merged before any round-86 statistic was computed).
- Scripts: `scripts86/common86.py`, `861_voynich.py`, `862_controls.py`, `863_verdict.py`, plus the post-hoc deviation scripts `864_edge_key.py`, `865_stripped.py`, `866_stripped_controls.py` and `867_undecorated.py`.
- Results: `results86/` (`voynich.json`, `controls.json`, `controls_edge_key.json`, `stripped.json`, `stripped_controls.json`, `undecorated.json`, `verdict.json`, `tables.md`, run logs).

No decipherment is claimed and no meanings are assigned. "Line-edge forms" names a statistical profile of first and last glyphs. It is not a grammatical claim.

## Verdict

**Preregistered verdict: inconclusive (instrument).**
- The LINE gate failed: the line composer read OPEN in 60%, 77% and 80% of seeds, so only 1 of 3 texts reached the required 80%.
- The cause is the edge family. Its matched-draw null is too narrow: on control seeds without any gap rule, the edge z has an sd of 1.6 to 1.8 instead of 1, so 13% to 37% of those seeds show a spurious edge signal.
- The coupling family passed every gate: NAT, LINE (coupled and not weaker in 97% to 100% of seeds), SEG, VSEG, VNEG and VSHUF.

**Secondary reading (D3 and D4, chosen after the gate was read): drawing gaps close the text like line breaks.** The run of writing between interruptions, not the written line as such, is the unit over which K42's dependence holds. The evidence:
1. **No dependence across drawing gaps.** 748 gap junctions on 111 pages:
   - gap junctions: G z +1.0, P +1.5, W +1.3 (page null; Holm min 0.22); bifolium null +0.7 / +1.7 / +1.5;
   - ordinary within-line junctions matched on page and position, same n: G +8.7 (sd 1.3), P +1.5, W +2.6;
   - line breaks matched on page: G +0.2, P +0.1, W -0.9.

   The gap is weaker than within-line on G (matched-pair swap test d z +4.3, p 0.002, Holm 0.006). It is not stronger than a break (D_brk G z -0.7). Junctions inside the same split lines give G +9.3 (D z +4.2, p 0.002). The issue's prediction was about +15 if open and about 0 if closed (with G's power here, about +9 if open); the observed value is +1.0.
2. **Not edge-glyph masking.** Dropping every junction whose next word starts with y/s/d/t, or whose previous word ends in m/g, leaves 454 undecorated gap junctions. They are still closed: G -0.1 against matched undecorated within-line +7.6 and breaks +1.1 (D z +3.8, p 0.003). With o and sh also dropped (n 216): +0.6 against +3.8 (D p 0.023).

   The same filter separates the controls cleanly:
   - prose that runs on across gaps but has edge rules written at them (LINEGR): undecorated gap junctions coupled in 30 of 30 seeds, weaker in 0;
   - the segment composer (SEG): coupled in 0, weaker in 30 of 30.

   Stripping the edge glyphs instead of dropping the junctions (round-70 style) also leaves G at null: Sa -0.9 and Sc -0.5, against within-line +4.0.
3. **The words beside a gap carry line-edge forms, partly.**
   - **After a gap (START):** z +19.7, or +10.9 calibrated by the null-control spread. The maximum over 270 null-control seeds is +6.7. Edge index EI 0.66 (0 = mid-line, 1 = line-first).
   - **Before a gap (END):** z +11.8, or +7.6 calibrated (null maximum +4.5). EI 0.24.
   - **Which glyphs.** After a gap, words start with y 14.8% and s 8.7%. Line-first words give 15.1% and 9.1%; middle words 3.6% and 2.3%. But t (0.1% after a gap against 5.1% line-first) and qo (3.1% against 16.1%, middle 14.7%) are depleted after gaps, so the after-gap set is not simply the line-first set. Before a gap, m/g is 2.8%, against 15.2% line-final and 1.3% middle.
   - The calibrated reading passes every gate (D3), and the Voynich then reads CLOSED (gap at null, weaker than within-line, edge-marked).
4. **Both powered cells agree.**
   - herbal A (n 494): gap G +0.9, within-line +4.1, break -0.5; START +14.9 (EI 0.72), END +8.9 (EI 0.28).
   - herbal B (n 157): gap G +2.3 (raw p 0.016, Holm 0.096), within-line +3.0, break -0.8; START +8.9 (EI 0.53), END +9.0 (EI 0.23).

   Herbal B is the one place where the gap sits nearer to within-line than to break on G. It is not significant after Holm.

**Reading.** In the line composer, a drawing gap is an ordinary junction: coupled at full within-line size, with mid-line forms on both sides. The Voynich does not look like that. Across a drawing the text restarts the way it does at a line break. Coupling drops to break level, including on junctions with no edge-type glyphs. The words after the gap lean strongly toward line-start forms (EI 0.66), and the words before it lean weakly toward the line-end class (EI 0.24). What K42 is a fact about is therefore the uninterrupted run of writing: a drawing that cuts the baseline closes the run as a line end does. The line-edge marking is weaker at gaps than at true line edges, especially for m/g. Its glyph mix also differs (no t-, few qo-), so a gap is not a full line edge.

## Controls

Gates are as preregistered: seeds meeting the rule, out of 30. A gate passes if 2 of 3 texts reach 80%.

| gate | rule | result | pass |
|---|---|---|---|
| NAT (running prose across lines and gaps) | coupled (OPEN or OPEN-MARKED) | Bede 100%, Herbarium 93%, Pittura 97% | yes |
| LINE (line composer, gaps ordinary) | OPEN | Bede 60%, Herbarium 77%, Pittura 80% | **no** (edge false positives: 37%, 23%, 20% of seeds) |
| SEG (segment composer, rules at gaps) | CLOSED | 93%, 90%, 97% | yes |
| VSEG (Voynich segments replaced by starts of other lines) | CLOSED | 100% | yes |
| VNEG (relabelled ordinary junctions) | weaker <= 10%, edge <= 10% | weaker 7%, edge 0% | yes |
| VSHUF (shuffled within page) | coupled <= 10% | 0% | yes |
| LINE under D3 (calibrated edge) | OPEN | 87%, 100%, 97% | yes |

Medians over 30 seeds (full table in `results86/tables.md`):

| control | labels | gap G / W z | matched within-line G / W | matched break G / W | D_wl W z | START z (EI) | END EI |
|---|---|---|---|---|---|---|---|
| NAT Herbarium | OPEN 26, OPEN-MARKED 2, PARTIAL 2 | +2.5 / +49.3 | +3.1 / +48.4 | +0.9 / +30.3 | -0.5 | -0.1 (0.00) | 0.00 |
| LINE Herbarium | OPEN 23, OPEN-MARKED 7 | +3.9 / +48.4 | +3.6 / +48.3 | -0.0 / -0.0 | -0.1 | -0.2 (-0.01) | 0.00 |
| SEG Herbarium | CLOSED 27, PARTIAL 3 | -0.3 / +0.2 | +3.7 / +43.7 | +0.0 / +0.2 | +21.4 | +31.0 (0.94) | 0.97 |
| SEGNR Herbarium | CLOSED-UNMARKED 27 | -0.4 / +0.3 | +3.5 / +48.5 | -0.1 / -0.0 | +22.5 | +0.4 (0.01) | 0.00 |
| LINEGR Herbarium | PARTIAL 30 | +0.9 / +31.1 | +3.4 / +44.3 | -0.1 / +0.2 | +13.0 | +31.9 (1.03) | 0.99 |
| VSEG | CLOSED 30 | -0.1 / -0.1 | +9.7 / +3.9 | +0.1 / +0.2 | +3.0 (G +5.2) | +30.9 (0.99) | n/a |
| VNEG | OPEN 28, PARTIAL 2 | +8.2 / +2.9 | +9.8 / +4.0 | +0.3 / -1.2 | +0.7 | -2.6 | -0.09 |
| VSHUF | INDETERMINATE 29 | -0.0 / -0.1 | +0.2 / +0.1 | -0.2 / +0.1 | -0.2 | +0.1 | n/a |

Bede and Pittura behave the same way. In prose, W carries the coupling: gap W +45 to +50 when open, and about 0 when the segments are independent. Prose G is weak (+1 to +4). In the Voynich it is the other way round: G is strong (within-line +8.7) and W is weak (+2.6 at n 748), so the Voynich reading rests on G.

In the relabelled control VNEG, 30 equal-n sets of ordinary junctions at gap positions give gap G between +5.3 and about +11 (median +8.2). The real gaps give +1.0.

## Voynich tables

| set | n | G z | P z | W z | G obs / null | W obs / null |
|---|---|---|---|---|---|---|
| gap junctions (page null) | 748 | +1.0 | +1.5 | +1.3 | 0.194 / 0.179 | 0.128 / 0.117 |
| gap junctions (bifolium null) | 748 | +0.7 | +1.7 | +1.5 | 0.194 / 0.184 | 0.128 / 0.115 |
| matched within-line (page), 10 draws | 748 | +8.7 (1.3) | +1.5 (1.1) | +2.6 (0.6) | | |
| matched within-line (bifolium) | 748 | +8.8 (1.7) | +1.7 (1.0) | +3.9 (0.8) | | |
| within-line junctions of the same split lines | 748 | +9.3 | +1.1 | +2.3 | 0.343 / 0.197 | 0.209 / 0.184 |
| matched breaks (page), 10 draws | 746 | +0.2 (0.4) | +0.1 (0.8) | -0.9 (0.5) | | |
| matched breaks (bifolium) | 746 | +1.0 (0.7) | +0.3 (0.6) | -1.3 (0.6) | | |

| difference test | G d (z, p) | P d (z, p) | W d (z, p) |
|---|---|---|---|
| D_wl (gap weaker than within-line) | +0.126 (+4.3, 0.002) | +0.021 (+0.7, 0.26) | +0.006 (+0.5, 0.34) |
| D_sameline | +0.130 (+4.2, 0.002) | -0.011 (-0.3, 0.62) | +0.013 (+0.9, 0.19) |
| D_brk (gap stronger than break) | -0.016 (-0.7, 0.74) | -0.023 (-0.8, 0.81) | -0.017 (-1.5, 0.94) |

| edge test | T | null mean (sd) | z (prereg) | z calibrated (D3) | z, position-key matching (D1) | EI |
|---|---|---|---|---|---|---|
| START (first unit after the gap) | 0.119 | -0.538 (0.033) | +19.7 | +10.9 | +14.7 | 0.66 |
| END (last unit before the gap) | -0.054 | -0.232 (0.015) | +11.8 | +7.6 | +8.0 | 0.24 |
| ALT (same first unit as the line) | 0.106 | 0.084 | +2.5 (no alternation; ratio 1.26) | | | |

| first unit | s | d | t | o | sh | ch | qo | y | n |
|---|---|---|---|---|---|---|---|---|---|
| after a gap | 0.087 | 0.138 | 0.001 | 0.245 | 0.087 | 0.158 | 0.031 | 0.148 | 748 |
| line-first (gap pages, not paragraph-initial) | 0.091 | 0.124 | 0.051 | 0.166 | 0.063 | 0.054 | 0.161 | 0.151 | 1,359 |
| middle words (gap pages) | 0.023 | 0.090 | 0.013 | 0.182 | 0.115 | 0.205 | 0.147 | 0.036 | 7,585 |

| last unit | m | g | m or g | n |
|---|---|---|---|---|
| before a gap | 0.024 | 0.004 | 0.028 | 748 |
| line-last (gap pages) | 0.120 | 0.032 | 0.152 | 1,585 |
| middle words (gap pages) | 0.012 | 0.001 | 0.013 | 7,585 |

Undecorated and stripped junctions (D4, D2):

| set | n gap | gap G / P / W | matched within-line G / P / W | matched break G | D_wl G (z, p) |
|---|---|---|---|---|---|
| undecorated narrow (no y/s/d/t start, no m/g end) | 454 | -0.1 / +1.0 / +1.2 | +7.6 / +1.5 / +3.3 | +1.1 | +3.8, 0.003 |
| undecorated wide (also no o/sh start) | 216 | +0.6 / +0.1 / +1.5 | +3.8 / +0.6 / +3.0 | -0.5 | +2.2, 0.023 |
| Sa (y/s/d/t/o/sh start stripped) | | -0.9 / -0.4 / +1.6 | +4.0 / +0.9 / +1.9 | +1.3 | +2.6 |
| Sc (Sa plus m/g end stripped) | | -0.5 / -0.5 / +1.7 | +4.0 / +0.9 / +2.0 | +1.4 | +2.2 |
| Sd (edge words dropped) | | -1.1 / -0.8 / +0.2 | -0.1 / -0.8 / +0.2 | -0.6 | +1.1 (no power) |

| undecorated prose control (10 seeds, median) | gap G / W | within-line G / W | coupled | weaker |
|---|---|---|---|---|
| LINEGR Bede / Herbarium / Pittura | +1.3 / +16.9, +1.4 / +15.3, +1.4 / +17.3 | +0.7 / +16.1, +1.4 / +15.1, +0.8 / +17.1 | 100% | 0% |
| SEG | +0.1 / -0.4, -0.7 / +0.2, +0.0 / -0.1 | +0.5 / +16.3, +1.3 / +16.2, +1.1 / +17.7 | 0% | 100% |
| LINE | +0.9 / +35.9, +3.1 / +34.8, +2.8 / +38.1 | +1.0 / +37.0, +2.7 / +34.4, +3.0 / +37.6 | 100% | 0-10% |

Cells (section x Currier, n >= 100; Holm over cells x 5):

| cell | n | gap G / P / W | within-line G / P / W | break G / P / W | START z (EI) | END z (EI) | Holm |
|---|---|---|---|---|---|---|---|
| herbal A | 494 | +0.9 / -0.5 / +0.9 | +4.1 / +0.3 / +1.7 | -0.5 / +0.1 / -0.5 | +14.9 (0.72) | +8.9 (0.28) | G 0.71; START, END 0.005 |
| herbal B | 157 | +2.3 / +1.6 / +0.9 | +3.0 / +2.3 / +2.2 | -0.8 / -0.3 / -1.7 | +8.9 (0.53) | +9.0 (0.23) | G 0.096; START, END 0.005 |

Biological B (58), pharmaceutical A (25) and others (14) were not tested.

## Deviations (dated 2026-11-21)

- **D0 (disclosure):** the gap extraction was run before the prereg, and record counts were printed and disclosed in it. After the prereg was merged, one smoke run of the LINE and SEG generators on Herbarium (seed 1) was printed to check the code; it was not used.
- **D1 (post hoc):** position-key edge matching. The preregistered null matched only middle words, while 94 after-gap words are line-final and some before-gap words are line-first. D1 matches on the distance from both line ends, including the edge positions. It did not remove the prose false positives (LINE edge rate 20% to 27%), so it is reported only as a sensitivity column (Voynich START +14.7, END +8.0).
- **D2 (post hoc):** stripping G at gaps. The prose control shows that stripping recovers only part of the masked coupling, because prose G is weak (LINEGR gap G 0.9 to 1.3 rises to 1.4 to 2.4 against within-line 2.2 to 3.7). D2 is therefore descriptive and is superseded by D4.
- **D3 (post hoc):** edge z divided by the sd of the edge z over the 270 null-edge control seeds (NAT, LINE, SEGNR; start 1.80, end 1.56). The same seeds are used to calibrate and to recheck the LINE gate. This is circular for the gate but not for the Voynich, whose calibrated z (+10.9 / +7.6) is above the largest null seed (+6.7 / +4.5).
- **D4 (post hoc):** coupling on undecorated junctions only. Added because LINEGR showed that edge rules written at gaps can lower G while the text runs on (PARTIAL in 30 of 30). The filter separates LINEGR from SEG in 100% of seeds.
- **ALT note:** the alternation test is uninformative here. The Voynich ratio (1.26) equals that of the Voynich segment composer (1.22), because it compares a word with its own line's first word, not with the previous line. Round 51's between-line alternation is not tested at gaps.

## Limits

- The preregistered verdict is inconclusive. The closure reading rests on D3 and D4, both chosen after the gate was read.
- The Voynich reading rests on glyph MI (G). Interior-glyph MI (P) and word-pair attestation (W) have little power at n 748 even inside lines (+1.5, +2.6), so they cannot tell gap from within-line by themselves.
- **No real text with line-internal illustration gaps** marked at line level was available. The prose controls are planted on the Voynich layout, so they show what the instrument can see, not how real illustrated herbals behave.
- Gaps come from one transcription (ZL3b `<->`, 6 `<~>`). Marks in other transcriptions and the ink positions of the drawings were not used. 87% of gap junctions are herbal (herbal A 66%), so this is mainly a statement about the herbal pages.
- Gaps lie late in the line (bucket (4,1) to (4,4) for 84%), so the matched within-line reference is late-line too. The edge glyphs at gaps are a partial line-edge set (y-, s-, d- yes; t- and qo- no; m/g weak). Whether that is a different "segment start" form or a diluted line start is open.
- Whether a gap closes the text because the scribe wrote the segments separately (in passes around the drawing) or because any stop of the pen closes the run cannot be told from text statistics.
