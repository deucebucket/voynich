# Round 47 preregistration: line-end mechanics and hybrid simulators with line rules

Written 2026-11-21, before any round-47 measurement. Refs #155, #188, #181 (scoreboard / tournament), follows round 37 (`scripts37/REPORT37_SIMULATORS.md`). Deviations go in a dated "Deviations" section at the end of the report, never silently.

No decipherment is claimed and no meanings are assigned. "Reproduces" keeps round 37's meaning: a simulator's mean lands within 2 combined sd of the Voynich value. It does not mean the manuscript was made that way.

## Why

Round 37 found that no simulator family reproduces the Voynich LINE: line-final and line-initial enriched words (M10, M11), line-first and line-last distinctiveness (M21, M22), the line-final g/m word-end class (M23: ratio 27.8 and 19.6 against at most 2.1 in every simulator), the first-word slot constraint (M18), and the qo/o and ch/sh twin density (M12, M13). The best families covered different slices (self-citation: doubling, twins, Zipf; grille and verbose: h2 and word length; abbreviation: vocabulary).

Two questions:
- **A.** In the real manuscript, is the line-final -m/-g class tied to SPACE (the scribe running out of room at the right edge and shortening the last word), as medieval line-end abbreviation is? Are line-first words longer or marked?
- **B.** Do the best round-37 families, with explicit LINE rules added, reproduce the line metrics, and which hybrid reproduces the most of the fingerprint?

Already known before this file (not new measurements): the line-final unit ratios of round 19/37 (m about 16, g about 26 times the line-middle share; y, n about 0.9; l, r about 0.6-0.7), and the line-initial excess of p, pch, dch, tch, t, s, y (round 19, round 36 T1). The exploration for this prereg looked at those unit counts and at which local texts have line breaks; no test below was run.

## Data

- Voynich: `lib10.load_corpus("voynich_running", version="10b")`, 35,070 tokens, 4,130 lines.
- Line geometry: the round-22 manifest `results22/work/voynich_manifest.json` (round 17 line detection mapped one-to-one to transcription lines): per line, centre `cy`, pitch, and the x-range `x0..x1` of the line's ink in round 17's deskewed full-resolution frame. 90 pages, about 1,240 lines. These are the only line boxes in the repo (the workshop boxes and data24 line data are derived from the same manifest).
- Real line-end control: the German Herbarium (Gart der Gesundheit, 1485 print) from the Gaskell and Bowern corpus (`ledger/sources/naibbe_2025_github/.../texts/Historical - German - Technical - German Herbarium.txt`), 1,838 lines with the original line breaks (line length CV 0.18) and the print's own abbreviations. Abbreviated token = one of `d`, `dz`, `od`, `vn`, `vñ`, `wz`, or any token carrying a nasal-bar/breve vowel (`ă ã õ ũ ŭ ǔ ū ű û`). The abbreviated Pliny of the same corpus is NOT used as a line-end control: its lines are the unabbreviated edition's lines (same line count, 229 hyphenated line ends in the unabbreviated file) with abbreviation applied afterwards, so its line breaks carry no scribal behaviour. No Latin manuscript diplomatic transcription with line breaks exists locally.
- Simulated scribe controls (known truth): (S+) Bede (`latin_bede` full text) laid into lines of 40 characters; when the next word does not fit and at least 3 characters of room remain, the scribe writes its first (room - 1) letters plus a suspension mark `~`, otherwise starts a new line with it. (S0) the same scribe without abbreviation (plain wrap).

## Part A: line-end mechanics in the real manuscript

Line classes (by the last word's last unit): **G** = m or g; **Y** = y; **O** = everything else.
Eligible line (all A tests): paragraph text, at least 3 words, not the paragraph's last line (paragraph-final lines are short by nature), no rare-glyph (`@`) unit in the last word.

**A1 image gap (90 pages).** Per page: right edge E = 90th percentile of `x1` over its eligible lines, left edge L0 = 10th percentile of `x0`. Glyph width of a line w = (x1 - x0) / (units on the line + words - 1) (a word space counted as one glyph). Gap after the last word, in glyph widths: g = max(0, E - x1) / w. Lines with x0 > L0 + 3w (indented, beside a figure) are excluded.
- Statistic: mean g(G) - mean g(O). Null: the G/Y/O labels permuted among the eligible lines of the same page, 2,000 permutations; z = (obs - null mean) / null sd, two-sided p.
- Secondary: (a) local edge E_loc = max x1 over the line and its neighbours in the same paragraph (lines i-1, i, i+1); (b) the room before the last word, (E - x1)/w + units of the last word (reported, not decisive: it mixes in the last word's own length).
- Power positive control: on the same eligible lines, plant labels G with probability rising with fullness (logistic in -g, slope set so that the G share stays at the observed share and the odds ratio between the fullest and the emptiest third is 2.0); 200 plants; the test must reach z ≤ -2 in ≥ 80% of plants.

**A2 text fullness (all pages).** For each eligible line: pre = units of the words before the last word (word spaces counted as one unit) / median total line length (same count) over the eligible lines of its page. Statistic: mean pre(G) - mean pre(O). Null: within-page label permutation, 2,000. Space hypothesis predicts pre(G) > pre(O) (the line was already full when the last word came).
- Positive control (P+): the within-page-shuffled Voynich (seed 4701; destroys the real line-end class), then a margin rule: a line-final word ending in n, r or l (with its preceding i/ii, e.g. -aiin, -ain, -ar, -al) is rewritten stem + m when pre ≥ the page median, with probability 0.6. Marker control (PM): the same rewrite at the same overall rate but regardless of pre. Negative (P0): the shuffled Voynich alone. Expected: P+ z ≥ 2; PM and P0 |z| < 2.

**A3 last-word length.** Mean units of line-final words / mean units of line-middle words, per class (G words at the line end against G words mid-line; O against O). Margin abbreviation predicts G line-final words shorter than G mid-line words (ratio < 1) more than the O baseline does. Bootstrap over pages (2,000) for the difference-in-ratios, 95% CI.

**A4 abbreviated-form partners.** For a word ending in m: stem X = the word minus the m. Full forms of X = X + {n, in, iin, r, l, ir}. Partner present = at least one full form occurs at a line-middle position (not first, not last) somewhere in the corpus. Statistic: PR_LF = share of line-final m tokens with a partner, PR_MID = the same for line-middle m tokens; difference with a page bootstrap (2,000) 95% CI. Also the full-form depletion ratio: line-final share / line-middle share of words ending in -in/-iin/-n, -r, -l, with a page bootstrap. Margin abbreviation of ordinary words predicts PR_LF > PR_MID (CI above 0) and full forms depleted at the line end (ratio < 0.8, CI below 1). Same statistics on P+, PM and P0 (above), and the Herbarium / S+ / S0 analogues (abbreviated token line-final enrichment ratio, fullness association, last-word length ratio).

**A5 line-initial words.** For non-paragraph-initial eligible lines: mean units of the first word / mean units of line-middle words; and the share of first words whose first unit is a gallows or bench gallows (k t p f, cth ckh cph cfh, tch kch pch fch) against line-middle words. Null: word order permuted within each line (1,000 permutations; the first word becomes a random word of its line); z. Image check (90 pages): x0 of lines whose first word starts with a gallows against other lines (outdented first letters), within-page permutation.

**A verdict rules.**
- "Line-final class tied to space" if A1 z ≤ -2 AND A2 z ≥ +2, with the A1 power control ≥ 80% and P+ passing. "Not tied to space at the power we have" if |z| < 2 on both with the controls passing. Anything else is "mixed", stated as such.
- "Line-final m words are abbreviated forms of mid-line words" if A4 PR_LF - PR_MID CI > 0 AND at least one full-form depletion ratio has CI below 1. Otherwise "not shown".
- A5: line-first words longer if z ≥ 2 on length; marked if z ≥ 2 on the gallows share.

## Part B: hybrid simulators with explicit line rules

Base settings (round 37 best of each family, code reused from `scripts37/sim37.py` unchanged): F1 `t9_bede`, F2 `abbr_heavy`, F3 `sc_k3`, F4 `grille_R40_cell`. Line rules are applied on top of the base output (same skeleton, same seeds as round 37 for the base corpus):

- **E (margin abbreviation).** Line capacity C = the Voynich line's own length in units + (words - 1) spaces (so the simulated lines are as long as the real ones). The scribe writes the line's words; if the last word would end beyond C + tol, it is shortened to its first max(1, room - 1) units plus a suspension mark (m with probability 0.875, else g: the Voynich m:g proportion at the line end). tol = 0 units (variant `t2`: 2 units). The base family's own words are otherwise untouched.
- **M (line-end marker, not space).** Control rule: the last word of each line gets the same suspension treatment (last unit replaced by the mark) at a fixed probability equal to E's mean rate for the same base, regardless of room. Separates "space-driven" from "positional marker".
- **O (line-start opener).** The first word of each non-paragraph-initial line, with probability 0.5, gets an opener unit drawn from the Voynich line-initial excess distribution (weights = positive part of first-word first-unit count minus its line-middle expectation, over non-paragraph-initial lines), prepended (probability 0.5) or replacing the first unit (0.5).
- **W (self-citation within the line).** F3 variant: the copy pool is the words already written on the current line (the previous line when the line is empty), against `sc_k3` (previous 3 lines, across lines).
- **GSC (grille vocabulary + self-citation copying).** Fresh words come from the F4 per-cell grille table (R = 40, step 1) instead of the slot pools; otherwise the F3 generator (k = 3 previous lines, p_fresh = 0.30, round-36 twin and slot edits). `gsc_P` adds the round-37 paragraph-opener gallows rule.

Settings (16; seeds 0-9, seed 10 = planted-target positive control): `t9_bede_E`, `t9_bede_EO`, `abbr_heavy_E`, `abbr_heavy_EO`, `sc_k3_E`, `sc_k3_EO`, `sc_k3_MO`, `sc_within`, `sc_within_EO`, `grille_cell_E`, `grille_cell_EO`, `gsc`, `gsc_EO`, `gsc_MO`, `gsc_EO_t2`, `gsc_P_EO`. Generator seed = 47000 + 100 · setting index + seed.

**Fingerprint.** Round 37's `common37.fingerprint` unchanged (M1-M23 and the 15b distance M24), plus four text-only line metrics added here (computed for Voynich, every hybrid, and regenerated round-37 base settings):
- X1 `lf_fullness`: A2's statistic (mean pre(G) - mean pre(O)).
- X2 `lf_G_share`: share of eligible lines in class G.
- X3 `lf_len_ratio`: mean units of line-final words / line-middle words (eligible lines).
- X4 `li_len_ratio`: mean units of first words of non-paragraph-initial eligible lines / line-middle words.
The image gap (A1) cannot be computed for text simulators; X1 is its text proxy.

**Scoring** exactly as round 37: z = (V - m) / sqrt(sd_seeds² + sd_V²), sd_V from the same 20 Voynich page-halves (round-37 split seeds 377000 + k; the Voynich fingerprint and M1-M23 split sd are taken from `results37/`, the X metrics' split sd computed here on the same halves), reproduce if |z| ≤ 2, D = RMS of |z| capped at 10. Ranking by the number of M1-M23 reproduced, then D. Also reported: count excluding M14, M15, M19 (round 37's weak metrics); count on the eight round-37 unreproduced metrics (M10, M11, M12, M13, M18, M21, M22, M23); count on X1-X4.
- Comparison rows: the four round-37 base settings (their round-37 scores).
- **G3-style separability:** nearest setting centroid on standardized M1-M23 + X1-X4, train seeds 0-6, test 7-9, over the 16 hybrids plus the 4 base settings (regenerated, X metrics added). Report (a) base-family accuracy (label = F1, F2, F3, F4, GSC), (b) line-rule accuracy (label = none, E, EO, MO, W, P), (c) setting accuracy. Criterion as round 37: family accuracy ≥ 0.80.
- **Positive control:** for each hybrid, seed 10 as the target with its own split-half sd (20 halves): own setting first and own setting reproducing ≥ 80% of M1-M23 (≥ 19 of 23) in at least 13 of 16 targets (80%).
- **Controls:** the within-page shuffled Voynich (round 37's 10 seeds) is scored on X1-X4 as well (expected: fails X1 and X3 if they are line-position effects; X2 it may keep, since the shuffle moves G words off the line end). Language controls are round 37's (unchanged code).

**B verdict.** The hybrid reproducing the most M1-M23 metrics is named, with its count on the eight unreproduced line/twin metrics. A line metric counts as newly reproduced if any hybrid reaches |z| ≤ 2 on it. E against M decides whether margin-driven abbreviation fits better than a positional marker on X1 (fullness) and the line metrics. If no hybrid reproduces a previously unreproduced metric, that is reported as the result.

## Registry

After the round: G3 status and evidence for `verbose-cipher-naibbe`, `latin-scribal-abbreviation`, `rugg-table-grille`, `timm-schinner-generator` from round 37 (G3 passes for the families as built) and round 47 (hybrids), worded narrowly; `hypotheses/SCOREBOARD.md` regenerated with `hypotheses/scoreboard.py`.

## Limits stated in advance

- The line boxes cover 90 of about 225 text pages, and their right edges include text that runs around drawings; E is a page percentile, E_loc a local alternative. Glyph width per line is an average; real glyphs vary in width.
- The hybrids are built with knowledge of the target (m:g ratio, line-initial units, line lengths from the skeleton). "Reproduces" means "can be made to reproduce".
- The Herbarium is a print, not a manuscript, and German, not Latin; it is the only local text with original line breaks and marked abbreviations.
- Ten seeds per setting, as round 37.
