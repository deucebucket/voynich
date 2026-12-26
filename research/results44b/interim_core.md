# Round 44b INTERIM (core block, rank variant) - not the verdict

Seeds complete: 20. Sources: latin, nahuatl, hebrew, italian, german. Calibrated advantage = DiD minus mean DiD of the other 4 core sources (the preregistered statistic uses all 9 others and comes with the full run).

| source | gain Voynich | gain noise | gain Timm | DiD noise | DiD Timm |
|---|---|---|---|---|---|
| latin | 0.094 [0.067, 0.121] | 0.103 [0.098, 0.107] | 0.010 [-0.002, 0.022] | -0.009 [-0.038, +0.020] | +0.084 [+0.058, +0.110] |
| nahuatl | 0.093 [0.076, 0.110] | 0.102 [0.098, 0.106] | -0.003 [-0.016, 0.010] | -0.010 [-0.028, +0.008] | +0.095 [+0.076, +0.115] |
| hebrew | 0.148 [0.126, 0.170] | 0.099 [0.095, 0.103] | -0.006 [-0.017, 0.006] | +0.049 [+0.024, +0.074] | +0.154 [+0.131, +0.177] |
| italian | 0.021 [0.016, 0.026] | 0.046 [0.030, 0.061] | -0.008 [-0.017, 0.000] | -0.025 [-0.040, -0.009] | +0.029 [+0.020, +0.039] |
| german | 0.112 [0.089, 0.134] | 0.105 [0.100, 0.109] | 0.007 [-0.011, 0.025] | +0.007 [-0.018, +0.032] | +0.105 [+0.074, +0.137] |

| test | CA [95% CI] | one-sided sign-flip p |
|---|---|---|
| noise latin | -0.014 [-0.043, +0.014] | 0.852 |
| noise nahuatl | -0.015 [-0.034, +0.003] | 0.948 |
| noise hebrew | +0.058 [+0.032, +0.084] | 0.000175 |
| noise italian | -0.034 [-0.057, -0.011] | 0.997 |
| noise german | +0.006 [-0.019, +0.030] | 0.319 |
| timm latin | -0.012 [-0.041, +0.017] | 0.801 |
| timm nahuatl | +0.002 [-0.016, +0.021] | 0.397 |
| timm hebrew | +0.075 [+0.046, +0.105] | 2.86e-05 |
| timm italian | -0.080 [-0.091, -0.069] | 1 |
| timm german | +0.014 [-0.016, +0.045] | 0.167 |

Holm over the 4 lead tests (interim comparison set): timm|nahuatl fail, timm|latin fail, noise|latin fail, noise|nahuatl fail
Latin minus Nahuatl (DiD noise): +0.001 [-0.032, +0.034], two-sided p 0.966
