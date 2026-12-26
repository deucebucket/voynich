## Rules written

| measure | gate | why | Voynich detect | Voynich Holm p | pass |
|---|---|---|---|---|---|
| M1 | uninformative | negative detected: bede_nat, timm | False | 0.363 | False |
| M2 | uninformative | positive failed: dante_nat, hymns_nat | False | 1 | False |
| M3a | uninformative | negative detected: bede_pseudo, bede_width, bede_nat, italian_prose, enc_bede, timm | False | 0.0808 | False |
| M3b | uninformative | negative detected: bede_pseudo, bede_width, bede_nat, italian_prose, enc_bede, timm | True | 8.85e-15 | False |
| M4 | uninformative | negative detected: bede_nat | False | 1 | False |
| M5 | informative | - | False | 1 | False |

Detections per corpus:

| corpus | M1 | M2 | M3a | M3b | M4 | M5 |
|---|---|---|---|---|---|---|
| voynich | . | . | . | yes | . | . |
| dante_nat | yes | . | yes | yes | . | . |
| hymns_nat | yes | . | yes | yes | . | . |
| psalms_nat | . | . | yes | yes | . | . |
| litany_nat | yes | . | yes | yes | . | yes |
| sim_resp | yes | . | yes | yes | . | yes |
| sim_melisma | . | . | yes | yes | yes | . |
| dante_pseudo | yes | . | yes | yes | . | . |
| dante_width | yes | . | . | yes | . | . |
| hymns_pseudo | . | . | yes | yes | . | . |
| hymns_width | . | . | yes | yes | . | . |
| psalms_pseudo | . | . | yes | yes | . | . |
| psalms_width | . | . | yes | yes | . | . |
| litany_pseudo | . | . | yes | yes | . | . |
| litany_width | . | . | yes | yes | . | . |
| bede_pseudo | . | . | yes | yes | . | . |
| bede_width | . | . | yes | yes | . | . |
| bede_nat | yes | . | yes | yes | yes | . |
| italian_prose | . | . | yes | yes | . | . |
| enc_bede | . | . | yes | yes | . | . |
| timm | yes | . | yes | yes | . | . |
| voy_shuf | . | . | . | . | . | . |

Layout (positive detected in natural / Voynich-skeleton / width-wrapped layout): {'M1': {'dante_nat': True, 'dante_pseudo': True, 'dante_width': True}, 'M2': {'dante_nat': False, 'dante_pseudo': False, 'dante_width': False}, 'M3a': {'litany_nat': True, 'litany_pseudo': True, 'litany_width': True}, 'M3b': {'litany_nat': True, 'litany_pseudo': True, 'litany_width': True}}

Verdict (written): **no verse, chant or refrain signature on informative measures**

## Rules A1

| measure | gate | why | Voynich detect | Voynich Holm p | pass |
|---|---|---|---|---|---|
| M1 | informative | - | False | 1 | False |
| M2 | informative | - | False | 6.46e-84 | False |
| M3a | informative | - | False | 0.168 | False |
| M3b | informative | - | False | 7.38e-15 | False |
| M4 | informative | - | False | 1 | False |
| M5 | informative | - | False | 1 | False |

Detections per corpus:

| corpus | M1 | M2 | M3a | M3b | M4 | M5 |
|---|---|---|---|---|---|---|
| voynich | . | . | . | . | . | . |
| dante_nat | yes | yes | . | . | . | . |
| hymns_nat | yes | . | . | . | . | . |
| psalms_nat | . | . | yes | yes | . | . |
| litany_nat | yes | . | yes | yes | . | yes |
| sim_resp | . | . | yes | . | . | yes |
| sim_melisma | . | . | . | . | yes | . |
| dante_pseudo | . | . | . | . | . | . |
| dante_width | . | . | . | . | . | . |
| hymns_pseudo | . | . | . | . | . | . |
| hymns_width | . | . | . | . | . | . |
| psalms_pseudo | . | . | . | . | . | . |
| psalms_width | . | . | . | . | . | . |
| litany_pseudo | . | . | yes | yes | . | . |
| litany_width | . | . | yes | yes | . | . |
| bede_pseudo | . | . | . | . | . | . |
| bede_width | . | . | . | . | . | . |
| bede_nat | . | . | . | . | . | . |
| italian_prose | . | . | . | . | . | . |
| enc_bede | . | . | . | . | . | . |
| timm | . | . | . | . | . | . |
| voy_shuf | . | . | . | . | . | . |

Layout (positive detected in natural / Voynich-skeleton / width-wrapped layout): {'M1': {'dante_nat': True, 'dante_pseudo': False, 'dante_width': False}, 'M2': {'dante_nat': True, 'dante_pseudo': False, 'dante_width': False}, 'M3a': {'litany_nat': True, 'litany_pseudo': True, 'litany_width': True}, 'M3b': {'litany_nat': True, 'litany_pseudo': True, 'litany_width': True}}

Verdict (A1): **no verse, chant or refrain signature on informative measures**


## Numbers (A1 statistics)

| corpus | M1 best gap: final ratio, Q z (Holm p) | M2 r_s (z) / r_g | M3a density x1e4 (Poisson p) | M3b coverage (z) | M4 E line-final run3 (n) | M5 J2/J1 (z) |
|---|---|---|---|---|---|---|
| voynich | g1: 1.00, z -0.8 (1) | 0.94 (-19.5) / 0.92 | 2.8 (0.042) | 0.0026 (+7.9) | 0.75 (z -1.8, n 530) | 0.96 (-1.5) |
| dante_nat | g2: 15.21, z +193.4 (0) | 0.34 (-71.2) / 0.30 | 9.1 (0) | 0.0222 (+40.9) | NA (0) | 1.13 (+4.6) |
| hymns_nat | g1: 2.16, z +8.2 (3.1e-16) | 0.96 (-6.5) / 0.96 | 12.0 (2.2e-16) | 0.0207 (+20.9) | 0.00 (z -0.3, n 1) | 1.07 (+0.9) |
| psalms_nat | g1: 1.14, z +0.5 (0.87) | 0.91 (-11.8) / 0.90 | 208.0 (1.1e-16) | 0.0835 (+91.9) | NA (0) | 0.91 (-4.2) |
| litany_nat | g1: 1.64, z +3.2 (0.0022) | 1.08 (+3.2) / 1.19 | 3496.8 (0) | 0.5110 (+45.5) | NA (0) | 1.36 (+13.8) |
| sim_resp | g3: 1.53, z +2.3 (0.035) | 0.90 (-27.7) / 0.90 | 384.2 (0) | 0.0641 (+342.0) | 0.00 (z -0.3, n 1) | 1628.12 (+26.6) |
| sim_melisma | g2: 1.18, z +1.2 (0.32) | 0.99 (-2.8) / 0.99 | 1.2 (0.026) | 0.0041 (+38.8) | 8.43 (z +101.8, n 1226) | 1.04 (+0.9) |
| dante_pseudo | g3: 1.57, z +2.4 (0.023) | 0.99 (-3.3) / 0.97 | 5.2 (6.5e-05) | 0.0098 (+31.9) | NA (0) | 1.03 (+0.8) |
| dante_width | g1: 0.82, z -1.0 (1) | 0.89 (-28.0) / 0.85 | 3.1 (0.037) | 0.0098 (+32.2) | NA (0) | 0.98 (-0.6) |
| hymns_pseudo | g1: 1.30, z +1.2 (0.36) | 0.99 (-1.6) / 0.99 | 6.8 (0.00045) | 0.0115 (+24.2) | 0.00 (z -0.4, n 1) | 1.12 (+1.6) |
| hymns_width | g1: 1.18, z +1.5 (0.21) | 0.89 (-11.6) / 0.88 | 3.2 (0.075) | 0.0086 (+20.0) | 0.00 (z -0.4, n 1) | 1.05 (+0.6) |
| psalms_pseudo | g2: 1.05, z +1.3 (0.32) | 0.98 (-5.1) / 0.98 | 20.0 (0) | 0.0583 (+89.3) | NA (0) | 0.85 (-7.3) |
| psalms_width | g2: 1.24, z +1.1 (0.4) | 0.88 (-25.9) / 0.86 | 29.3 (3.3e-16) | 0.0615 (+92.0) | NA (0) | 0.85 (-7.7) |
| litany_pseudo | g1: 1.12, z +1.4 (0.24) | 1.04 (+3.7) / 1.04 | 1475.3 (1.3e-15) | 0.4707 (+39.3) | NA (0) | 0.90 (-2.7) |
| litany_width | g2: 1.21, z +1.3 (0.27) | 0.85 (-11.0) / 0.79 | 820.2 (0) | 0.4832 (+34.3) | NA (0) | 0.88 (-3.3) |
| bede_pseudo | g2: 1.13, z +0.8 (0.66) | 0.99 (-2.8) / 0.99 | 1.2 (0.035) | 0.0052 (+44.7) | 0.00 (z -0.4, n 2) | 1.04 (+1.1) |
| bede_width | g3: 1.09, z +0.9 (0.52) | 0.89 (-25.9) / 0.88 | 3.3 (3.1e-07) | 0.0069 (+63.8) | 4.18 (z +1.7, n 2) | 1.14 (+3.1) |
| bede_nat | g2: 1.14, z +2.0 (0.067) | 1.00 (+0.5) / 1.01 | 34.6 (0) | 0.0109 (+77.8) | 14.51 (z +4.0, n 2) | 0.90 (-3.9) |
| italian_prose | g1: 0.84, z -0.8 (1) | 0.98 (-4.8) / 0.97 | 10.1 (1.1e-13) | 0.0249 (+90.1) | NA (0) | 1.00 (+0.2) |
| enc_bede | g2: 1.13, z +0.8 (0.66) | 0.99 (-2.8) / 0.99 | 1.2 (0.035) | 0.0052 (+44.7) | 0.00 (z -0.4, n 2) | 1.04 (+1.1) |
| timm | g2: 1.58, z +2.0 (0.072) | 1.02 (+9.6) / 1.03 | 2.8 (0.025) | 0.0012 (+3.8) | 1.15 (z +1.0, n 466) | 0.98 (-1.1) |
| voy_shuf | g3: 1.01, z +1.9 (0.096) | 1.00 (+0.8) / 1.00 | 0.8 (0.85) | 0.0000 (-1.7) | 0.80 (z -1.3, n 530) | 0.97 (-0.8) |
