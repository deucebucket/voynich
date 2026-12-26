# PREREG 49r: keyed reading order per hand and per Currier language (rule-10 rerun of round 49)

Sub-round id `49r`. Files: `rounds_rerun/R49r/` (this prereg, scripts, report); results `results49r/`
(tracked, round key `49r` in tools/ledger). Written 2026-11-28 before any 49r evaluation. Never edited
after results exist; changes go in `ADDENDUM49R_A.md`.

## 1. What is rerun and why

- Original: `scripts49/PREREG49_READ_ORDER.md`, `scripts49/REPORT49_READ_ORDER.md`, `scripts49/common49.py`,
  `results49/search.jsonl`, `results49/pc.json`, `results49/verdict.json`. The hypothesis is the owner's;
  the wording is referenced to the ledger's Research Questions sheet and is not repeated here.
- Scope review (row `49`, rating `good`, recommended grade `keep Partial Support`), `rerun_what`: "200 null
  seeds; repeat per hand and per Currier (the convergence map now says C10+ must be stated per hand); one
  alternative transcription". `reason`: "nwce z -30 on 30 seeds, pooled over hands; direction families are
  blind and covered only later (R119)".
- Claim under test (REPORT49 verdict): "No tested keyed reading order makes the Voynich text more
  language-like than the same search finds in text with no hidden order. Every word-order family makes
  Voynich worse" (best-order gains -0.023 to -0.025, z -10 to -24 against 30 shuffled and 30 Timm search
  nulls). It supports constraint C10 ("no tested transposition improves it", K48 / K17).
- Statistic (imported): `scripts49/common49.search_corpus(tokens, label, seed, nm, battery=False)`: families
  A (line), C (every-nth), D (column-wise), E (columnar transposition, exhaustive keys 2-6, hill climb 7-8 with
  8 restarts), objective `Corpus.nwce` (= lib10.next_word_cond_entropy, checked by `common49.selftest`), gain
  = (nwce original - nwce best order) / den, den = mean nwce of 30 within-page shuffles of that corpus
  (`lib10.null_dist(next_word_cond_entropy, tokens, "within_page", 30)`, as `common49.null_means` computes
  it). Hill-climb seed 4910 + s as in round 49.
- Not rerun (stated deviations): family B (glyph reversal; needs the round-15b battery distance, which is not
  defined for hand-sized strata, and it was flagged search-biased), family G (circle text, 2,347 tokens, not
  split by hand; its positive control failed), and `D_gain` (the 35-language pool distance is defined only at
  full corpus size). D_gain entered the original verdict only for a positive family; if any family turns out
  Holm-significant positive here, that is reported as "more word-to-word structure, language-likeness not
  measured" and an addendum runs D_gain on the pooled corpus.

### Disclosure of numbers seen before this prereg

A timing pilot ran `search_corpus` once on ZL (all, Hand 3, Hand 1) with den set to the raw nwce instead of
the shuffle mean (so the scale is off by under 3%), and printed gains: all A +0.0002, C -0.0244, D -0.0231,
E -0.0246; Hand 3 A +0.0006, C -0.0226, D -0.0238, E -0.0206; Hand 1 A +0.0017, C -0.0103, D -0.0128,
E -0.0091. Search time: 11 s (all), about 4.5 s (one hand). Nothing below was chosen after seeing them.

## 2. Design

- Transcriptions: primary `zl`; alternative `it` (lib_r10 running, glyph carving, spaces split). Replication
  criterion: the ZL outcome of each primary cell must have the same sign and p < 0.05 (same direction) in IT.
  RF, GC, CD, FG are not run (cost; the statistic is word-level and IT is the transcription with the most
  independent word division in the EVA family; stated).
- Strata (6 per transcription): all; Hand 1, Hand 2, Hand 3 (page-header hand); Currier A, Currier B. A
  stratum is the set of its pages; orders act inside pages / paragraphs, so a stratum is a complete corpus.
  Hand 1 and Currier A share all but 752 tokens (Hand 3's two A pages); both are reported as registered.
- Null corpora per stratum and transcription: 200 within-page shuffles of the stratum (`lib10.shuffle_tokens`,
  seeds 49000+s; den reused from the stratum, as round 49 did) and 200 Timm texts generated on the stratum's
  tokens (`lib_r10.controls.timm`, seeds 49100+s; own den). The identical search runs on every null corpus.
- Per family f and stratum: z_s, z_t of the Voynich gain against the two nulls; p_f = 1 - Phi(min(z_s, z_t))
  (round 49 rule 1, parametric, one-sided for "the order adds structure"); the empirical ranks are reported
  (p_emp floor 1/201). The 200-draw search nulls are below rule 10's 1,000 for a p-value; this is a stated
  deviation (each draw is a full key search, 4-11 s), and the parametric p is the decision value as in the
  original.
- Second direction (registered, "makes worse"): q_f = Phi(max(z_s, z_t)) (both nulls above the Voynich gain).
- Own-shuffle null for the transcribed order (C10 nwce per stratum): the Voynich nwce ratio against 200
  within-page shuffles (seeds 1000+k), mean, sd, z, saved draws.

### Holm

Primary family: families A, C, D, E x 6 ZL strata = 24 p_f values, Holm at 0.05; the "worse" direction q_f is
a second family of 24, Holm at 0.05.

## 3. Controls (lib_r10 seven, each stratum)

| Gate | Control | Expected | Pass rule |
|---|---|---|---|
| NC-LANG | Bede, Caesar, Dante, Decameron, encrypted Latin, correct order, laid on the stratum skeleton (seed s: text rotated by 7919 s + 1 words), 30 seeds on ZL, seed 0 on IT | no improvement | a seed "shows improvement" if gain > 0 and z_s >= 1.645; family f is flagged **search-biased** in that stratum if any language control shows improvement in more than 3 of 30 seeds |
| NULL-SHUF | within-page shuffled Voynich, 200 seeds | the multiplicity null itself (chance gains) | reported; its gains must not be saturated (sd > 0) |
| NULL-TIMM | Timm on the stratum, 200 seeds | multiplicity null | reported; sd > 0 |
| PC-E | Bede and Dante on the stratum skeleton (seed s rotation), columnar transposition per page with a seeded random key of length 3, 5, 7 (`490_pc.job_E` logic, key from `random.Random("pc49r|stratum|lang|n|s")`); full family-E search (`common49.columnar_search`, seed 4900 + s) | exact recovery of page / n / key | >= 90% of 30 seeds in each language x length cell |
| PC-C | the same texts enciphered by the inverse of every5_inv and of every3 (round 49's `490_pc.FIXED` list) | the best family-C order is the recovering one (every5_inv, every3) | >= 90% per cell |
| PC-D | enciphered by the inverse of col_page (round 49's list) | best family-D order is col_page | >= 90% per cell |
| PC-A | enciphered by the inverse of boustro_odd, rev_lines, rtl (round 49's list) | recovering order | >= 90% per cell; rev_lines and rtl are expected to fail as in round 49 (pair statistics are direction-blind), so family A is expected to be uninformative |

A family whose PC fails in a stratum is uninformative there (round 49 rule): it stays in the Holm count but
cannot give a positive. PCs run on ZL strata only (the control texts do not depend on the transcription
beyond the skeleton).

## 4. Power (planted keyed order, sizes below 10% included)

- P-E: Bede on the stratum skeleton, a fraction f of its pages enciphered with one columnar key of length 5
  (f in 0.05, 0.10, 0.25, 0.50, 0.75, 1.0), 30 seeds per f and stratum (ZL). Detection uses the Voynich rule:
  the planted text's family-E gain has z >= 1.645 against **both** of the stratum's Voynich-derived nulls.
  Gate P-E(stratum): detection >= 90% at f = 1.0 (the effect the original PCs covered); otherwise a non-
  significant family E in that stratum is labelled underpowered (pilot), not a rejection of H-order.
- The f < 1 points show how partial a keyed order can be before one global key misses it; reported only.

## 5. Decision rules and wording

- A family finds an order that adds structure in a stratum iff its PC passes, it is not search-biased, p_f is
  Holm-significant and the gain is > 0 (D_gain then as in section 1).
- REPLICATES: in every ZL stratum no family finds such an order, and for C, D and E the "worse" direction is
  Holm-significant (q_f), with IT agreeing (same sign, p < 0.05) — "No tested keyed reading order makes the
  text more structured in any hand or Currier language; every informative family makes each stratum worse."
- NARROWER: the round-49 pattern holds in some strata only (say which), or holds in ZL but not in IT.
- DOES_NOT_REPLICATE: a family finds an order that adds structure in a powered stratum (candidate, not
  certified, no reading attached).
- BLIND for a stratum where P-E fails and PC-C / PC-D fail (no informative family left).
- Per-hand consequence for C10: the per-stratum own-shuffle nwce ratios and the per-stratum outcomes are
  reported side by side so that the convergence instruction ("state C10+ per hand") can be judged together
  with rerun AAr.

## 6. Runtime

Search: about 11 s per pooled corpus, 4-8 s per stratum. 2 transcriptions x 6 strata x 400 null searches
plus about 1,000 control and plant searches: about 12 CPU hours, 4 worker processes (nice 10), about 3 h wall.

## 7. Deviations

None at registration.
