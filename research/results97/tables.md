# Round 97 tables

Closure verdict: **UNIT at line breaks (partial: D instrument failed)**; D: inconclusive (instrument; Voynich reads INCONCLUSIVE); B: BELOW

## Gates

```
{
 "G1_DIST_D": 0.9,
 "G2_UNIT_D": 0.3,
 "G3_PROSE_D": {
  "latin_bede": 1.0,
  "pliny_la": 1.0,
  "herbarium_de": 0.9666666666666667
 },
 "G1_DIST_B": 0.9,
 "G2_UNIT_B": 1.0,
 "G3_PROSE_B": {
  "latin_bede": 0.9666666666666667,
  "pliny_la": 1.0,
  "herbarium_de": 0.8333333333333334
 },
 "G4_SHUF_decay": 0.1,
 "G5_DREL_D": 0.03333333333333333
}
```

## Controls (30 seeds)

| control | n | D readings | B readings | closure | median E1 / F | median D / B excess |
|---|---|---|---|---|---|---|
| DIST | 30 | ON 27, INCONCLUSIVE 3 | ON 27, INCONCLUSIVE 2, BELOW 1 | DISTANCE 27, INCONCLUSIVE 3 | 0.087 / 0.007 | 0.025 / -0.005 |
| UNIT | 30 | INCONCLUSIVE 21, BELOW 9 | BELOW 30 | INCONCLUSIVE 21, UNIT 9 | 0.162 / 0.104 | 0.009 / 0.003 |
| latin_bede | 30 | INCONCLUSIVE 30 | INCONCLUSIVE 29, BELOW 1 | INCONCLUSIVE 30 | 0.018 / 0.018 | 0.015 / 0.023 |
| pliny_la | 30 | INCONCLUSIVE 30 | INCONCLUSIVE 30 | INCONCLUSIVE 30 | 0.017 / 0.019 | -0.010 / 0.017 |
| herbarium_de | 30 | INCONCLUSIVE 29, BELOW 1 | INCONCLUSIVE 25, BELOW 5 | INCONCLUSIVE 30 | 0.063 / 0.070 | 0.030 / 0.053 |
| SHUF | 30 | INCONCLUSIVE 27, BELOW 3 | BELOW 30 | INCONCLUSIVE 27, UNIT 3 | 0.122 / 0.122 | 0.054 / 0.018 |
| DREL | 30 | INCONCLUSIVE 29, BELOW 1 | BELOW 30 | INCONCLUSIVE 29, UNIT 1 | 0.131 / 0.102 | 0.068 / 0.017 |

## Voynich primary

| set | n | mean xa | G excess [95%] | z (page) | z (bifolium) | P z |
|---|---|---|---|---|---|---|
| E1 | 989 | 0.39 | +0.132 [+0.094, +0.170] (z +6.8, p 4.89e-12 / 1) | +11.7 | +11.3 | +2.1 |
| E2 | 988 | 0.77 | +0.170 [+0.128, +0.213] (z +7.8, p 3.35e-15 / 1) | +15.9 | +15.1 | +3.9 |
| E3 | 989 | 0.99 | +0.132 [+0.094, +0.170] (z +6.8, p 6.46e-12 / 1) | +12.0 | +11.6 | +3.0 |
| E4 | 988 | 1.22 | +0.115 [+0.081, +0.148] (z +6.8, p 7.34e-12 / 1) | +10.3 | +11.1 | +2.9 |
| E5 | 989 | 1.87 | +0.091 [+0.054, +0.127] (z +4.9, p 5.25e-07 / 1) | +7.9 | +7.8 | +2.2 |
| D | 135 | 2.37 (median) | +0.051 [-0.046, +0.148] (z +1.0, p 0.151 / 0.849) | +1.2 | +1.1 | -0.4 |
| B | 731 | 44.05 (median) | +0.018 [-0.015, +0.052] (z +1.1, p 0.142 / 0.858) | +1.3 | +1.1 | +2.2 |
| D-matched in-line refs | 135 | 1.94 | +0.112 [+0.000, +0.223] (z +2.0, p 0.0248 / 0.975) | +2.5 | | |
| U (uncertain spaces, descriptive) | 456 | 0.71 | +0.474 | +19.1 | | |

| quantity | estimate [95%] (z, p>0 / p<0) |
|---|---|
| trend | +0.029 [-0.015, +0.073] (z +1.3, p 0.0976 / 0.902) |
| far | +0.103 [+0.076, +0.130] (z +7.5, p 4.05e-14 / 1) |
| upper_slope | +0.068 [+0.027, +0.109] (z +3.2, p 0.000617 / 0.999) |
| D_minus_matched | -0.056 [-0.212, +0.101] (z -0.7, p 0.758 / 0.242) |
| B_minus_far | -0.085 [-0.130, -0.039] (z -3.6, p 1 / 0.000133) |
| D_minus_far | -0.052 [-0.156, +0.053] (z -1.0, p 0.834 / 0.166) |
| c | +0.091 [+0.053, +0.130] (z +4.6, p 1.82e-06 / 1) |
| D_pred_m1 | +0.107 [+0.078, +0.135] (z +7.3, p 1.11e-13 / 1) |
| D_delta_m1 | -0.056 [-0.159, +0.048] (z -1.0, p 0.853 / 0.147) |
| B_pred_m1 | +0.091 [+0.053, +0.130] (z +4.6, p 1.82e-06 / 1) |
| B_delta_m1 | -0.073 [-0.127, -0.020] (z -2.7, p 0.996 / 0.0037) |
| B_delta_m1_pitch | -0.086 [-0.133, -0.038] (z -3.5, p 1 / 0.000215) |
| S_all | +0.133 [+0.114, +0.152] (z +13.7, p 5.35e-43 / 1) |

M1: {"m1": {"a": 0.0934853781539249, "c": 0.0913322174366524, "lam": 1.0}, "lin": {"a": 0.16926190321918555, "b": -0.0393862369283603}}
Predictions: {"D": {"m1": 0.10655752577310837, "lin": 0.0728500216861349, "flat_last": 0.08989737096519737, "obs": 0.0519926921425195}, "B": {"m1": 0.09133293364377215, "lin": 0.0, "flat_last": 0.08989737096519737, "obs": 0.017646005372342094, "m1_pitch": 0.10376111426304993}}

Holm: {"far": 1.6182579581123813e-13, "B_free": 0.0003988097974385223, "decay": 0.19512492050105784, "D_free": 0.24223995562075146}; plateau True; D_m1_below False; B_m1_below True

## Secondary

- 1_span: bins [0.162, 0.247, 0.139, 0.124, 0.044], D +0.065 (n 242), B +0.018; F +0.084 [+0.060, +0.109] (z +6.8, p 6.78e-12 / 1); D-matched +0.051 [-0.053, +0.156] (z +1.0, p 0.169 / 0.831); B-F -0.069 [-0.110, -0.029] (z -3.3, p 1 / 0.000419); reading D INCONCLUSIVE, B BELOW
- 2_anchored: bins [0.168, 0.177, 0.147, 0.124, 0.077], D +0.052 (n 135), B +0.016; F +0.098 [+0.063, +0.133] (z +5.4, p 2.73e-08 / 1); D-matched -0.033 [-0.148, +0.083] (z -0.6, p 0.709 / 0.291); B-F -0.084 [-0.131, -0.038] (z -3.5, p 1 / 0.000201); reading D INCONCLUSIVE, B BELOW
- 3_undecorated: bins [0.146, 0.193, 0.151, 0.137, 0.096], D +0.087 (n 71), B +0.023; F +0.116 [+0.086, +0.147] (z +7.4, p 5.7e-14 / 1); D-matched -0.018 [-0.183, +0.148] (z -0.2, p 0.584 / 0.416); B-F -0.092 [-0.145, -0.038] (z -3.3, p 1 / 0.000428); reading D INCONCLUSIVE, B BELOW
- 4_collider raw bins: x [0.38, 0.75, 0.97, 1.23, 1.68], excess vs collider null [0.173, 0.211, 0.117, 0.083, 0.085], z [14.0, 16.8, 9.0, 6.6, 6.9]
- 5_pitch: {"B_pitch_median": 2.32, "B_delta_m1_pitch": {"mean": -0.0856105334101471, "sd": 0.024313868921692072, "z": -3.5210576188377845, "lo95": -0.13326571649666355, "hi95": -0.03795535032363064, "p_le0": 0.999785085396362, "p_ge0": 0.00021491460363800037, "n_rep": 1000}, "m1_pred_at_pitch": 0.10376111426304993}
- 6_D_all: n 242, D excess +0.066 (z +2.1); D-F -0.033 [-0.116, +0.050] (z -0.8, p 0.781 / 0.219); reading INCONCLUSIVE
- 8_pilot replication: narrow n 739 gap 0.60 excess +0.309 z +24.8; middle n 742 gap 0.97 excess +0.110 z +10.4; wide n 732 gap 1.37 excess +0.027 z +2.5
