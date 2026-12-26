### Final-glyph ink extent (tail beyond the body, x-heights; threshold 1.5 stroke widths)

| unit | position | n | total | body | tail median | tail mean | share tail >= 0.2 |
|---|---|---|---|---|---|---|---|
| d | line_final | 26 | 1.07 | 0.97 | 0.094 | 0.112 | 0.115 |
| g | line_final | 20 | 1.26 | 1.14 | 0.051 | 0.080 | 0.100 |
| l | line_final | 82 | 1.26 | 1.12 | 0.075 | 0.149 | 0.134 |
| m | line_final | 91 | 1.37 | 1.26 | 0.048 | 0.097 | 0.099 |
| n | line_final | 166 | 1.47 | 1.36 | 0.045 | 0.157 | 0.205 |
| r | line_final | 64 | 1.38 | 1.26 | 0.077 | 0.137 | 0.172 |
| s | line_final | 34 | 1.47 | 1.36 | 0.051 | 0.104 | 0.118 |
| y | line_final | 302 | 1.12 | 1.04 | 0.043 | 0.083 | 0.086 |
| d | mid_line | 97 | 1.14 | 1.02 | 0.098 | 0.136 | 0.155 |
| e | mid_line | 22 | 0.80 | 0.44 | 0.200 | 0.246 | 0.500 |
| k | mid_line | 23 | 1.73 | 1.63 | 0.046 | 0.120 | 0.174 |
| l | mid_line | 975 | 1.18 | 1.07 | 0.095 | 0.116 | 0.131 |
| m | mid_line | 43 | 1.33 | 1.27 | 0.051 | 0.105 | 0.116 |
| n | mid_line | 796 | 1.33 | 1.24 | 0.059 | 0.109 | 0.099 |
| o | mid_line | 258 | 1.00 | 0.90 | 0.087 | 0.112 | 0.109 |
| r | mid_line | 976 | 1.20 | 1.08 | 0.080 | 0.116 | 0.125 |
| s | mid_line | 199 | 1.45 | 1.32 | 0.094 | 0.135 | 0.171 |
| t | mid_line | 26 | 2.24 | 2.18 | 0.062 | 0.112 | 0.115 |
| y | mid_line | 2302 | 1.04 | 1.00 | 0.042 | 0.067 | 0.052 |

### Tail tests (AUC = P(tail of first group > tail of second), page-bootstrap 95% CI)

| test | n | AUC | CI |
|---|---|---|---|
| mg_vs_other_tail|line_final | 111 | 0.472 | 0.418 to 0.536 |
| m_vs_other_tail|line_final | 91 | 0.475 | 0.412 to 0.552 |
| g_vs_other_tail|line_final | 20 | 0.463 | 0.347 to 0.608 |
| mg_vs_other_tail|mid_line | 48 | 0.526 | 0.431 to 0.611 |
| m_vs_other_tail|mid_line | 43 | 0.530 | 0.447 to 0.617 |
| m_lineEnd_vs_midline_tail | 91 | 0.424 | 0.326 to 0.524 |
| n_lineEnd_vs_midline_tail | 166 | 0.470 | 0.417 to 0.525 |
| y_lineEnd_vs_midline_tail | 302 | 0.530 | 0.490 to 0.567 |
| l_lineEnd_vs_midline_tail | 82 | 0.424 | 0.360 to 0.491 |
| r_lineEnd_vs_midline_tail | 64 | 0.465 | 0.388 to 0.548 |

### Room gradient on S (G vs all)

| measure | lines | pages | P(G) by third | z | p one-sided | OR per third (CI) |
|---|---|---|---|---|---|---|
| raw | 504 | 83 | 0.117 / 0.163 / 0.169 | +1.53 | 0.074 | 1.34 (0.92-2.00) |
| body | 504 | 83 | 0.117 / 0.163 / 0.169 | +1.51 | 0.082 | 1.34 (0.94-2.01) |
| left | 504 | 83 | 0.128 / 0.199 / 0.113 | -0.14 | 0.588 | 0.97 (0.67-1.39) |
| round-73 manifest gap, same lines | 504 | 83 | 0.117 / 0.175 / 0.155 | +1.17 | 0.134 | 1.26 (0.87-1.83) |
| R_class, all 798 round-73 lines | 798 | 88 | 0.119 / 0.180 / 0.203 | +2.84 | 0.0028 | 1.51 (1.16-2.02) |

Holm (3 primary tests): {'body': 0.16356728654269145, 'left': 0.5884823035392921, 'class': 0.008398320335932814}

### Retention

- retention_body: OR 1.340 -> 1.340, rho 1.00 (CI 1.00 to 1.00), dlogOR CI -0.000 to 0.000
- retention_left: OR 1.340 -> 0.974, rho -0.09 (CI -4.81 to 0.58), dlogOR CI -0.527 to -0.139
- R_class on all 798 lines: OR 1.508 -> 1.508, rho 1.00 (CI 1.00 to 1.00)

### Controls (100 seeds)

| control | measure | rate p < 0.05 | mean z | mean OR |
|---|---|---|---|---|
| C2 tail 0.5 xh on pseudo-G | raw | 0.78 | +2.64 | 1.74 |
| C2 tail 0.5 xh on pseudo-G | body | 0.08 | +0.14 | 1.05 |
| C2 tail 0.5 xh on pseudo-G | left | 0.03 | +0.01 | 1.02 |
| C2 tail 1.0 xh on pseudo-G | raw | 1.00 | +3.99 | 2.33 |
| C2 tail 1.0 xh on pseudo-G | body | 0.08 | +0.14 | 1.05 |
| C2 tail 1.0 xh on pseudo-G | left | 0.03 | +0.01 | 1.02 |
| C2 tail 1.5 xh on pseudo-G | raw | 1.00 | +4.86 | 2.89 |
| C2 tail 1.5 xh on pseudo-G | body | 0.08 | +0.14 | 1.05 |
| C2 tail 1.5 xh on pseudo-G | left | 0.03 | +0.01 | 1.02 |
| C3 random_labels_no_tail | raw | 0.01 | -0.05 | 1.01 |
| C3 random_labels_no_tail | body | 0.01 | -0.04 | 1.01 |
| C3 random_labels_no_tail | left | 0.02 | -0.04 | 1.01 |
| C3 random_labels_random25pct_tail_T1.0 | raw | 0.04 | -0.04 | 1.01 |
| C3 random_labels_random25pct_tail_T1.0 | body | 0.00 | -0.04 | 1.01 |
| C3 random_labels_random25pct_tail_T1.0 | left | 0.02 | -0.04 | 1.01 |
| C4 planted room OR1.5 | raw | 0.69 | +2.35 | 1.59 |
| C4 planted room OR1.5 | body | 0.77 | +2.59 | 1.67 |
| C4 planted room OR1.5 | left | 0.69 | +2.15 | 1.53 |
| C4 planted room OR3.4 | raw | 1.00 | +6.17 | 3.75 |
| C4 planted room OR3.4 | body | 1.00 | +7.12 | 4.99 |
| C4 planted room OR3.4 | left | 1.00 | +5.91 | 3.43 |

C1: {"T0.5": {"median_recovered_tail_over_T": 1.0, "iqr": [0.9821428571428572, 1.0204081632653061], "median_body_edge_shift_xh": 0.0, "share_body_edge_moved_gt_0p1xh": 0.013592233009708738}, "T1.0": {"median_recovered_tail_over_T": 1.0, "iqr": [1.0, 1.0], "median_body_edge_shift_xh": 0.0, "share_body_edge_moved_gt_0p1xh": 0.013592233009708738}, "base_tail_xh_median": 0.05128205128205128}
