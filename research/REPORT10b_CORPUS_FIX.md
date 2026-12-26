# Round 10b: corpus fix (issues #103 and #92)

Round-10 files, scripts and reports are untouched. New: `scripts10/02_build_corpora10b.py`, `data10/corpora10b.json`, `scripts10/03_paragraph_initial_recheck.py`, `results10b/verify.json`, `results10b/paragraph_initial_recheck.json`. `lib10` gained a `version` argument (`L.load_corpus(name, version="10b")`, `L.tokenize(w, "10b")`, `L.merge_uncertain_spaces(t, version="10b")`); the default is the round-10 corpus.

## What changed
- Words with ZL `@NNN;` codes are kept as words. Each code is one unit (`@132`); split-gallows halves `@132/@133/@155/@196` are ordinary rare units and the letters between them stay ordinary glyphs (`c@132;hsc@133;hain` = c @132 h s c @133 h a i n).
- `cph`, `cfh` are multi-glyph units (`MULTI_B`).
- **Decision to confirm:** the ZL apostrophe (`ch'y`, 97 records) is also kept, as its own unit `'`. 4 of the 27 lost paragraph-initial words are apostrophe words (`ke'chdy`, `tshdch'ey`, `toairch'y`, `fc'hhdar`), so #103's count of 27 needs them (23 carry @-codes, 4 carry `'`). No meaning is assigned to the mark. To restrict the fix to @-codes, drop `'` from `OK_NEW` and `_RARE`.
- Everything else is identical: the script first rebuilds the round-10 Voynich views with the old rules and asserts equality, then builds the new ones.

## Counts (old to new)
| view | tokens | paragraph-initial | brk flags |
|---|---|---|---|
| voynich_all | 38,765 to 39,018 (+253) | 713 to 740 | 221 to 0 |
| voynich_running | 34,873 to 35,070 (+197) | 713 to 740 | 243 to 76 |

voynich_all now equals voynich_raw (no record dropped). All 27 recovered paragraph-initial words are present and flagged (all in running text). The diff of matched tokens shows only intended changes: unit splits of 284 tokens containing cph/cfh, plus `li`/`lf`/`brk` flags next to recovered words; 0 unexplained. The four language controls are byte-identical (copied from corpora10.json). They keep the OLD skeleton, N = 34,873, so Voynich is now 197 tokens longer than the controls (not rebuilt, to keep the regression check; matched-size comparisons are off by 0.6%).

Mechanism: the dropped opener left the next word as an unflagged line-initial word. Round-14 `position_classes` then skipped that paragraph entirely (it requires a `pi` first token) and counted the next word under `L_first_nonpi`.

## Paragraph-initial statistics, old to new (30-seed within_page nulls, same R14 code)
The old column reproduces results14/profile.json exactly (P_first once 0.4902, n 712).

| statistic | old | new |
|---|---|---|
| R14 P_first once-only (n) | 49.0% (712), z 29.4 | 50.9% (739), z 25.5 |
| R14 P_first rare (count <= 3) | 66.3% | 67.5% |
| R14 PL1_rest once-only | 20.4% | 21.0% |
| R14 L_first_nonpi once-only | 16.7% | 17.0% |
| first line once-only, pos 1 / 2 / 3 / 4 / 5 | 49.0 / 19.9 / 20.9 / 17.7 / 17.7% | 50.8 / 21.0 / 21.1 / 19.2 / 18.1% |
| first line pos 6 / 7 / 8 / 9 / 10+ | 20.8 / 19.6 / 21.1 / 23.9 / 22.5% | 20.7 / 20.1 / 22.1 / 24.3 / 22.9% |
| later lines once-only | 11.2% | 11.7% |
| page-first line: once-only, words/line | 27.4%, 8.71 | 28.8%, 8.88 |
| mid-page paragraph opener (n lines): once-only | 22.0% (523) | 22.5% (533) |
| ordinary lines: once-only | 11.3% | 11.7% |
| last line of page / of paragraph: once-only | 14.9% / 12.5% | 15.3% / 13.1% |
| gallows-initial tokens: line-initial / paragraph-initial | 28.0% / 18.7% | 28.1% / 18.8% |
| o+gallows: line-initial / paragraph-initial | 5.4% / 0.5% | 5.3% / 0.5% |

Conclusion: no published conclusion changes. The opener once-only rate moves up by about 1.9 points (49 to 51%); every shape and every z stays strongly significant (the z drops a little because the opener set now carries more rare words). The "flat across the first line, stops at the line break" pattern holds (pos 2-10+ all 18-24%, later lines 11.7%). Page-first lines still look like paragraph openers by content.

Caveat on the page-first table: the old column reproduces the published once-only, words/line and n values (207 / 523 / 3,399 / 207), but not the published "start with a gallows" column (84% / 83% / 8.9%). Here it is the first unit being t/k/p/f (62% / 55% / 6%); the original definition was not in a script and could not be recovered. The old and new columns are comparable with each other. The last-line-of-paragraph n is 515 here, not 523.
