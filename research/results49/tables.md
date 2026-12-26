| Family | Voynich best order | Gain | Shuffled null mean (sd) max | z_s | Timm null mean (sd) max | z_t | p | Holm p | D_gain | PC | Lang. improvement |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A_line | rtl | -0.0001 | +0.0006 (0.0006) +0.0020 | -1.2 | +0.0009 (0.0009) +0.0031 | -1.2 | 0.88 | 1 | -0.045 | FAIL | no |
| B_glyph | mirror | -0.1429 | -0.1293 (0.0014) -0.1258 | -10.0 | +0.0004 (0.0008) +0.0025 | -170.9 | 1 | 1 | -0.143 | pass | yes |
| C_every_nth | every2 | -0.0237 | +0.0018 (0.0011) +0.0042 | -23.5 | +0.0013 (0.0015) +0.0041 | -16.1 | 1 | 1 | -0.125 | pass | no |
| D_column | col_par | -0.0226 | +0.0011 (0.0011) +0.0032 | -21.1 | -0.0000 (0.0022) +0.0036 | -10.4 | 1 | 1 | -0.109 | pass | no |
| E_columnar | paragraph|8 31270645 | -0.0245 | +0.0039 (0.0012) +0.0068 | -23.5 | +0.0031 (0.0014) +0.0061 | -19.4 | 1 | 1 | -0.133 | pass | no |
| G_circle | rot50 | +0.0078 | +0.0058 (0.0035) +0.0137 | +0.6 | +0.0061 (0.0035) +0.0142 | +0.5 | 0.313 | 1 |  | FAIL | no |

| Family | latin_bede | italian_dante | italian_prose | hebrew_biblical | arabic_quran |
|---|---|---|---|---|---|
| A_line | -0.0006 (rev_page) | -0.0000 (rev_page) | -0.0001 (rev_page) | +0.0003 (rev_page) | +0.0000 (rev_page) |
| B_glyph | -0.2936 (glyph_rev) | -0.0499 (glyph_rev) | -0.0771 (glyph_rev) | -0.0125 (mirror) | +0.1378 (mirror) |
| C_every_nth | -0.0481 (every2) | -0.0732 (every2) | -0.0765 (every2) | -0.0699 (every2) | -0.1054 (every2) |
| D_column | -0.0575 (col_page) | -0.0909 (col_page) | -0.1042 (col_par_inv) | -0.1325 (col_par_inv) | -0.2010 (col_par_inv) |
| E_columnar | -0.0568 (paragraph|8) | -0.0867 (page|8) | -0.1010 (paragraph|7) | -0.1350 (paragraph|8) | -0.2050 (paragraph|8) |

| Corpus/order | D_nearest | nwce_ratio | mi1_excess | h2 | lfirst_js | llast_js |
|---|---|---|---|---|---|---|
| voynich_orig | 1.4428 | 0.9714 | 0.0615 | 2.6076 | 0.1406 | 0.0642 |
| voynich_A_line | 1.4877 | 0.9715 | 0.0617 | 2.6724 | 0.0476 | 0.0185 |
| shuffled_A_line_mean | 1.5939 | 0.9997 | 0.0003 | 2.6764 | 0.0029 | 0.0020 |
| timm_A_line_mean | 1.4623 | 0.9902 | 0.0076 | 3.8888 | 0.0011 | 0.0007 |
| voynich_B_glyph | 1.5857 | 0.9738 | 0.0618 | 2.6079 | 0.0657 | 0.1616 |
| shuffled_B_glyph_mean | 1.7246 | 1.0026 | 0.0002 | 2.6764 | 0.0024 | 0.0024 |
| timm_B_glyph_mean | 1.4620 | 0.9908 | 0.0076 | 3.8887 | 0.0009 | 0.0009 |
| voynich_C_every_nth | 1.5682 | 0.9951 | 0.0087 | 2.6743 | 0.0027 | 0.0029 |
| shuffled_C_every_nth_mean | 1.5907 | 0.9985 | 0.0019 | 2.6768 | 0.0031 | 0.0020 |
| timm_C_every_nth_mean | 1.4626 | 0.9898 | 0.0085 | 3.8887 | 0.0010 | 0.0007 |
| voynich_D_column | 1.5517 | 0.9940 | 0.0092 | 2.6746 | 0.0090 | 0.0053 |
| shuffled_D_column_mean | 1.5921 | 0.9991 | 0.0009 | 2.6768 | 0.0031 | 0.0020 |
| timm_D_column_mean | 1.4649 | 0.9911 | 0.0083 | 3.8888 | 0.0011 | 0.0006 |
| voynich_E_columnar | 1.5762 | 0.9959 | 0.0054 | 2.6775 | 0.0060 | 0.0019 |
| shuffled_E_columnar_mean | 1.5830 | 0.9964 | 0.0037 | 2.6768 | 0.0029 | 0.0019 |
| timm_E_columnar_mean | 1.4638 | 0.9880 | 0.0100 | 3.8888 | 0.0009 | 0.0006 |
| shuffled_orig_mean | 1.5953 | 1.0002 | 0.0003 | 2.6765 | 0.0030 | 0.0020 |
| timm_orig_mean | 1.4624 | 0.9911 | 0.0076 | 3.8887 | 0.0010 | 0.0007 |
