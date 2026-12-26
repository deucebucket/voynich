## v1 vs v2 (test: round 46's 18 pages, 257 lines; CER vs ZL with spaces unless stated; 95% page-bootstrap CIs; diff = CER(v1 as published) - CER(this), paired)

| reader | val CER | test CER vs ZL | diff vs v1 | glyph-only | vs RF1b folded (glyph) | without f35r/f57r | word acc |
|---|---|---|---|---|---|---|---|
| v1 as published (round 46) | - | **0.183** [0.132, 0.256] | +0.000 [0.000, 0.000] | 0.183 | 0.189 | 0.142 | 0.572 |
| v1 on corrected lines (no retraining) | 0.106 | **0.136** [0.102, 0.176] | +0.047 [-0.016, 0.120] | 0.134 | 0.139 | 0.129 | 0.633 |
| v2 FULL | 0.105 | **0.108** [0.079, 0.154] | +0.074 [0.008, 0.148] | 0.105 | 0.110 | 0.103 | 0.687 |
| FULL - LINE | 0.101 | **0.114** [0.084, 0.159] | +0.069 [0.003, 0.137] | 0.109 | 0.115 | 0.107 | 0.673 |
| FULL - DATA | 0.103 | **0.130** [0.094, 0.170] | +0.053 [-0.011, 0.130] | 0.126 | 0.132 | 0.123 | 0.636 |
| FULL - AUG (best on validation) | 0.100 | **0.109** [0.081, 0.150] | +0.074 [0.010, 0.146] | 0.105 | 0.110 | 0.103 | 0.690 |
| FULL - SYN | 0.914 | **0.923** [0.917, 0.927] | -0.740 [-0.790, -0.666] | 0.907 | 0.907 | 0.923 | 0.000 |
| FULL - MODEL | 0.100 | **0.109** [0.080, 0.155] | +0.073 [0.008, 0.147] | 0.105 | 0.110 | 0.103 | 0.683 |
| v1map + LM (ZL-trained) | 0.102 | **0.132** [0.099, 0.172] | +0.050 [-0.012, 0.123] | 0.130 | 0.134 | 0.126 | 0.645 |

## Controls

- C1 Lima prints: CER 0.061 [0.049, 0.077] (glyph-only 0.051); rule <= 0.15: pass (round 46: 0.057).
- N1 training nulls: null0 0.740, null1 0.731, null2 0.718; rule each >= 0.60 and >= 2 x best (0.217): pass.
- N2 evaluation null (30 seeds), best: real 0.109, null mean 0.836 sd 0.0055 min 0.826, z = -131, ratio 0.13; below every seed: True.

## Training runs

| run | train lines | best val CER | best epoch | epochs run |
|---|---|---|---|---|
| full | 2754 | 0.105 | 11 | 12 |
| noline | 2754 | 0.101 | 11 | 12 |
| nodata | 800 | 0.103 | 9 | 12 |
| noaug | 2754 | 0.100 | 10 | 12 |
| nosyn | 2754 | 0.914 | 2 | 7 |
| nomodel | 2754 | 0.099 | 11 | 12 |
| null0 | 2754 | 0.752 | 4 | 8 |
| null1 | 2754 | 0.766 | 6 | 8 |
| null2 | 2754 | 0.754 | 3 | 8 |
| ctl | 873 | 0.060 | 11 | 12 |

## Per-scribe heads (validation CER)

- full: hands ['1', '2', '3'], without 0.1054, with 0.1061, kept: False

## Per stratum (CER vs ZL)

| stratum | v1 | best v2 | lines |
|---|---|---|---|
| h1|herbal | 0.156 | 0.131 | 123 |
| h2|biological | 0.159 | 0.082 | 43 |
| h2|herbal | 0.152 | 0.067 | 35 |
| h3|stars | 0.161 | 0.112 | 45 |
| h5|herbal | 0.730 | 0.145 | 11 |

## Per unit (recall vs ZL, all 18 test pages)

| unit | n | v1 recall | v2 recall |
|---|---|---|---|
| <sp> | 1856 | 0.873 | 0.901 |
| o | 1327 | 0.866 | 0.926 |
| e | 1000 | 0.843 | 0.893 |
| y | 988 | 0.840 | 0.924 |
| a | 711 | 0.835 | 0.910 |
| i | 700 | 0.869 | 0.924 |
| d | 694 | 0.847 | 0.931 |
| ch | 687 | 0.840 | 0.898 |
| k | 499 | 0.888 | 0.952 |
| l | 498 | 0.821 | 0.920 |
| n | 378 | 0.878 | 0.931 |
| r | 339 | 0.823 | 0.853 |
| t | 325 | 0.837 | 0.892 |
| sh | 294 | 0.813 | 0.908 |
| q | 290 | 0.876 | 0.959 |
| s | 126 | 0.603 | 0.690 |
| p | 79 | 0.658 | 0.810 |
| cth | 68 | 0.721 | 0.824 |
| ckh | 55 | 0.745 | 0.927 |
| m | 46 | 0.543 | 0.848 |
| f | 22 | 0.545 | 0.364 |
| h | 15 | 0.133 | 0.467 |
| cph | 12 | 0.667 | 0.583 |
| g | 10 | 0.000 | 0.200 |
| cfh | 7 | 0.429 | 0.714 |
| c | 4 | 0.250 | 0.000 |
| b | 3 | 0.000 | 0.000 |
| x | 3 | 0.000 | 0.000 |

Top confusions (ZL -> v2): a->o 15, s->r 14, o->a 14, t->k 12, ch->sh 8, ch->e 8, r->s 7, o->y 7, sh->ch 7, o->e 6, r->l 6, l->d 6, e->ch 6, f->p 4, i->e 4

## Remaining errors of the best v2 (O7)

| type | edits | share |
|---|---|---|
| edge deletion run | 395 | 0.329 |
| other substitution | 187 | 0.156 |
| deletion (common glyph) | 180 | 0.150 |
| insertion | 114 | 0.095 |
| word break deleted | 97 | 0.081 |
| word break inserted | 48 | 0.040 |
| word break vs glyph | 37 | 0.031 |
| gallows/bench | 31 | 0.026 |
| o/a | 29 | 0.024 |
| deletion (gallows/bench) | 28 | 0.023 |
| rare glyph | 21 | 0.018 |
| ch/sh | 15 | 0.013 |
| y/o | 11 | 0.009 |
| deletion (rare glyph) | 6 | 0.005 |

Line-edge deletion runs: v1 0.279 of edits, v2 0.329.

## Clipping fraction (O4)

- Test lines: round 46 published crops 0.521, round 46 rule at the map row 0.241, v2 crops 0.191.
- All mapped lines: round 46 rule 0.292, v2 0.196.
