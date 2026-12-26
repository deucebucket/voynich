## Positive control

corpora 41; top-1 0.683; top-3 0.854; top-1 same language 0.707; Voynich own-half rank 1; PASS = False

| held-out sample | rank of own corpus | three nearest | D to own | D to nearest other |
|---|---|---|---|---|
| greek_nt | 20 | old_english, kabyle_nt, greek_herodotus | 1.20 | 0.47 |
| old_georgian | 15 | greek_herodotus, uyghur_ud, basque_1571 | 1.33 | 0.87 |
| turkish_bible | 14 | basque_1571, geez, greek_herodotus | 0.95 | 0.74 |
| ocs | 9 | old_georgian, sanskrit_vedic, old_east_slavic | 1.10 | 0.81 |
| mongolian_wiki | 5 | greek_herodotus, old_english, basque_1571 | 0.79 | 0.69 |
| coptic_bohairic | 5 | coptic_sahidic, uyghur_ud, gothic | 0.78 | 0.63 |
| italian_prose | 3 | gothic, italian_dante, italian_prose | 0.42 | 0.35 |
| german_luther | 2 | malay_indonesian, german_luther, romani_nt | 0.68 | 0.65 |
| old_east_slavic | 2 | ocs, old_east_slavic, uyghur_ud | 0.60 | 0.44 |
| basque_1571 | 2 | greek_herodotus, basque_1571, gothic | 0.53 | 0.46 |
| armenian_classical | 2 | kabyle_nt, armenian_classical, old_norse | 0.66 | 0.66 |
| syriac_peshitta | 2 | persian_shahnameh, syriac_peshitta, italian_dante | 0.58 | 0.48 |
| kabyle_nt | 2 | coptic_bohairic, kabyle_nt, romani_nt | 0.57 | 0.57 |
| old_french | 1 | old_french, italian_prose, gothic | 0.31 | 0.45 |
| old_english | 1 | old_english, old_norse, gothic | 0.38 | 0.51 |
| old_norse | 1 | old_norse, old_french, greek_byzantine | 0.48 | 0.64 |
| gothic | 1 | gothic, italian_dante, basque_1571 | 0.33 | 0.47 |
| czech_kralice | 1 | czech_kralice, armenian_classical, old_norse | 0.37 | 0.55 |
| hungarian_bible | 1 | hungarian_bible, old_georgian, armenian_classical | 0.63 | 0.64 |
| romani_nt | 1 | romani_nt, malay_indonesian, hindi_bible | 0.19 | 0.50 |
| hindi_bible | 1 | hindi_bible, tibetan_classical, vietnamese_bible | 0.47 | 0.72 |
| greek_byzantine | 1 | greek_byzantine, italian_prose, greek_herodotus | 0.30 | 0.41 |
| greek_herodotus | 1 | greek_herodotus, italian_prose, italian_dante | 0.41 | 0.60 |
| hebrew_biblical | 1 | hebrew_biblical, korean_bible, geez | 0.40 | 0.61 |
| arabic_quran | 1 | arabic_quran, greek_nt, kannada_bible | 1.01 | 1.15 |
| geez | 1 | geez, hebrew_biblical, korean_bible | 0.48 | 0.58 |
| persian_shahnameh | 1 | persian_shahnameh, old_french, syriac_peshitta | 0.42 | 0.61 |
| uyghur_ud | 1 | uyghur_ud, coptic_sahidic, old_east_slavic | 0.22 | 0.54 |
| coptic_sahidic | 1 | coptic_sahidic, uyghur_ud, greek_herodotus | 0.52 | 0.61 |
| chinese_classical | 1 | chinese_classical, vietnamese_bible, hindi_bible | 0.58 | 1.35 |
| sanskrit_vedic | 1 | sanskrit_vedic, turkish_bible, czech_kralice | 0.68 | 0.70 |
| tibetan_classical | 1 | tibetan_classical, hindi_bible, romani_nt | 0.32 | 0.69 |
| akkadian | 1 | akkadian, tibetan_classical, hindi_bible | 0.92 | 1.13 |
| korean_bible | 1 | korean_bible, hebrew_biblical, greek_herodotus | 0.59 | 0.80 |
| kannada_bible | 1 | kannada_bible, korean_bible, old_georgian | 0.45 | 0.93 |
| vietnamese_bible | 1 | vietnamese_bible, hindi_bible, tibetan_classical | 0.56 | 1.12 |
| malay_indonesian | 1 | malay_indonesian, romani_nt, basque_1571 | 0.38 | 0.53 |
| nahuatl_nt | 1 | nahuatl_nt, kannada_bible, arabic_quran | 0.48 | 1.12 |
| latin_bede | 1 | latin_bede, latin_caesar, old_georgian | 0.21 | 0.52 |
| latin_caesar | 1 | latin_caesar, old_georgian, latin_bede | 0.29 | 0.49 |
| italian_dante | 1 | italian_dante, old_french, italian_prose | 0.30 | 0.50 |
| voynich | 1 | voynich, korean_bible, greek_nt | 0.46 | 3.46 |

tau (same language, different text, full size) = 1.17: latin_bede|latin_caesar 0.77, italian_dante|italian_prose 0.84, greek_nt|greek_herodotus 1.17; median nearest-neighbour distance between different languages = 0.64


## Languages nearest to Voynich, full size (34,873 tokens)

| # | item | flags | D | boot D median [5%, 95%] | P(rank 1) | P(top 3) | boot rank median [5%, 95%] |
|---|---|---|---|---|---|---|---|
| 1 | hungarian_bible | (later text)  | 6.15 | 2.89 [2.49, 3.46] | 0.02 | 0.08 | 12 [2, 28] |
| 2 | geez | T  | 6.18 | 2.84 [2.33, 3.35] | 0.08 | 0.37 | 7 [1, 22] |
| 3 | latin_bede |  | 6.24 | 2.89 [2.35, 3.64] | 0.07 | 0.20 | 10 [1, 30] |
| 4 | italian_dante |  | 6.32 | 2.85 [2.41, 3.65] | 0.03 | 0.15 | 8 [2, 22] |
| 5 | greek_herodotus |  | 6.33 | 2.87 [2.41, 3.48] | 0.08 | 0.20 | 8 [1, 27] |
| 6 | gothic |  | 6.38 | 2.91 [2.45, 3.53] | 0.05 | 0.13 | 10 [1, 23] |
| 7 | ocs |  | 6.42 | 2.98 [2.59, 3.65] | 0.03 | 0.08 | 15 [2, 30] |
| 8 | mongolian_wiki | T (later text)  | 6.45 | 3.12 [2.52, 3.61] | 0.00 | 0.02 | 17 [4, 32] |
| 9 | korean_bible | (later text)  | 6.47 | 2.83 [2.30, 3.44] | 0.13 | 0.33 | 6 [1, 23] |
| 10 | persian_shahnameh | T  | 6.48 | 3.14 [2.68, 3.71] | 0.00 | 0.00 | 25 [13, 33] |
| 11 | chinese_classical |  | 6.50 | 2.68 [2.13, 3.32] | 0.38 | 0.77 | 2 [1, 5] |
| 12 | coptic_bohairic | T  | 6.50 | 3.15 [2.65, 3.72] | 0.00 | 0.00 | 23 [10, 33] |
| 13 | italian_prose |  | 6.56 | 2.95 [2.43, 3.53] | 0.02 | 0.10 | 9 [2, 24] |
| 14 | nahuatl_nt | (later text)  | 6.57 | 2.98 [2.53, 3.51] | 0.00 | 0.02 | 12 [5, 25] |
| 15 | greek_nt | T  | 6.57 | 2.93 [2.41, 3.76] | 0.02 | 0.10 | 12 [2, 28] |
| 16 | kannada_bible | (later text)  | 6.58 | 3.06 [2.62, 3.75] | 0.00 | 0.05 | 20 [3, 34] |
| 17 | sanskrit_vedic |  | 6.58 | 2.88 [2.53, 3.75] | 0.02 | 0.10 | 13 [2, 29] |
| 18 | kabyle_nt | (later text)  | 6.59 | 3.12 [2.69, 3.58] | 0.00 | 0.00 | 23 [8, 33] |
| 19 | turkish_bible | T (later text)  | 6.61 | 3.13 [2.71, 3.72] | 0.00 | 0.02 | 24 [7, 33] |
| 20 | latin_caesar |  | 6.63 | 2.94 [2.47, 3.61] | 0.05 | 0.17 | 12 [1, 31] |
| 21 | syriac_peshitta | T  | 6.63 | 3.17 [2.74, 3.79] | 0.00 | 0.00 | 27 [14, 34] |
| 22 | hindi_bible | T (later text)  | 6.68 | 3.15 [2.71, 3.77] | 0.00 | 0.00 | 27 [12, 33] |
| 23 | old_french |  | 6.69 | 2.99 [2.54, 3.59] | 0.00 | 0.03 | 16 [4, 29] |
| 24 | arabic_quran | T  | 6.70 | 3.03 [2.54, 3.73] | 0.00 | 0.02 | 19 [5, 32] |
| 25 | armenian_classical | T  | 6.73 | 3.27 [2.78, 3.81] | 0.00 | 0.00 | 29 [20, 34] |
| 26 | basque_1571 | (later text)  | 6.74 | 3.03 [2.45, 3.52] | 0.00 | 0.03 | 14 [4, 30] |
| 27 | malay_indonesian | (later text)  | 6.74 | 2.95 [2.51, 3.59] | 0.00 | 0.00 | 14 [5, 26] |
| 28 | vietnamese_bible | (later text)  | 6.75 | 3.16 [2.77, 3.70] | 0.00 | 0.00 | 25 [19, 30] |
| 29 | czech_kralice | (later text)  | 6.79 | 3.26 [2.77, 3.79] | 0.00 | 0.00 | 30 [18, 34] |
| 30 | old_norse |  | 6.84 | 3.09 [2.62, 3.74] | 0.00 | 0.00 | 21 [6, 33] |
| 31 | german_luther | (later text)  | 6.86 | 3.01 [2.52, 3.63] | 0.00 | 0.00 | 18 [7, 28] |
| 32 | hebrew_biblical | T  | 6.91 | 3.07 [2.60, 3.81] | 0.02 | 0.03 | 20 [5, 33] |
| 33 | tibetan_classical |  | 6.95 | 3.48 [3.06, 4.09] | 0.00 | 0.00 | 34 [32, 35] |
| 34 | romani_nt | T (later text)  | 6.97 | 3.16 [2.61, 3.63] | 0.00 | 0.00 | 24 [10, 30] |
| 35 | old_east_slavic |  | 7.34 | 3.43 [2.91, 3.99] | 0.00 | 0.00 | 33 [28, 35] |

## Language+transform pairs nearest to Voynich, full size (top 40; bootstrap ranks are among the bootstrapped set)

| # | item | flags | D | boot D median [5%, 95%] | P(rank 1) | P(top 3) | boot rank median [5%, 95%] |
|---|---|---|---|---|---|---|---|
| 1 | greek_nt+mark_edge | T  | 5.90 | 2.74 [2.13, 3.24] | 0.07 | 0.17 | 14 [1, 41] |
| 2 | syriac_peshitta+mark_edge | T  | 5.93 | 2.92 [2.46, 3.52] | 0.00 | 0.00 | 34 [11, 62] |
| 3 | hungarian_bible+mark_edge | (later text)  | 6.05 | 2.87 [2.47, 3.47] | 0.00 | 0.05 | 32 [5, 58] |
| 4 | hungarian_bible+alpha | (later text)  | 6.08 | 2.74 [2.27, 3.40] | 0.00 | 0.02 | 16 [5, 47] |
| 5 | latin_bede+mark_edge |  | 6.12 | 2.96 [2.39, 3.53] | 0.00 | 0.00 | 38 [4, 66] |
| 6 | italian_dante+alpha |  | 6.12 | 2.65 [2.08, 3.31] | 0.07 | 0.18 | 15 [1, 32] |
| 7 | greek_herodotus+mark_edge |  | 6.12 | 2.74 [2.22, 3.48] | 0.03 | 0.08 | 20 [2, 62] |
| 8 | hungarian_bible+mark_type | (later text)  | 6.13 | 2.84 [2.40, 3.58] | 0.00 | 0.02 | 30 [8, 59] |
| 9 | hungarian_bible+none | (later text)  | 6.15 | 2.89 [2.49, 3.46] | 0.00 | 0.00 | 39 [15, 62] |
| 10 | sanskrit_vedic+mark_edge |  | 6.16 | 2.75 [2.29, 3.57] | 0.07 | 0.10 | 24 [1, 57] |
| 11 | geez+mark_type | T  | 6.16 | 2.80 [2.32, 3.65] | 0.00 | 0.02 | 26 [5, 53] |
| 12 | hungarian_bible+abjad | (later text)  | 6.18 | 2.91 [2.51, 3.51] | 0.00 | 0.00 | 37 [14, 62] |
| 13 | geez+none | T  | 6.18 | 2.84 [2.33, 3.35] | 0.02 | 0.03 | 28 [5, 51] |
| 14 | latin_bede+alpha |  | 6.18 | 2.55 [1.94, 3.37] | 0.23 | 0.45 | 4 [1, 31] |
| 15 | geez+alpha | T  | 6.18 | 2.79 [2.21, 3.41] | 0.05 | 0.07 | 20 [1, 53] |
| 16 | hungarian_bible+abbr_susp | (later text)  | 6.18 | 3.01 [2.56, 3.60] | 0.00 | 0.00 | 42 [20, 63] |
| 17 | vietnamese_bible+mark_edge | (later text)  | 6.20 | 2.59 [2.03, 3.25] | 0.08 | 0.30 | 6 [1, 27] |
| 18 | mongolian_wiki+mark_edge | T (later text)  | 6.23 | 3.00 [2.58, 3.63] | 0.00 | 0.00 | 46 [11, 67] |
| 19 | latin_bede+mark_type |  | 6.23 | 2.93 [2.41, 3.72] | 0.00 | 0.02 | 39 [9, 65] |
| 20 | latin_bede+none |  | 6.24 | 2.89 [2.35, 3.64] | 0.02 | 0.03 | 32 [10, 63] |
| 21 | geez+abbr_susp | T  | 6.24 | 2.94 [2.54, 3.60] | 0.00 | 0.00 | 45 [10, 64] |
| 22 | italian_dante+mark_type |  | 6.25 | 2.75 [2.18, 3.32] | 0.05 | 0.08 | 14 [1, 39] |
| 23 | greek_herodotus+alpha |  | 6.27 | 2.67 [2.10, 3.28] | 0.02 | 0.13 | 10 [2, 36] |
| 24 | persian_shahnameh+alpha | T  | 6.28 | - | - | - | - |
| 25 | persian_shahnameh+verbose | T  | 6.29 | 2.77 [2.14, 3.44] | 0.00 | 0.02 | 15 [4, 37] |
| 26 | ocs+mark_edge |  | 6.30 | - | - | - | - |
| 27 | greek_herodotus+mark_type |  | 6.31 | - | - | - | - |
| 28 | geez+mark_edge | T  | 6.32 | - | - | - | - |
| 29 | italian_dante+none |  | 6.32 | 2.85 [2.41, 3.65] | 0.00 | 0.02 | 31 [8, 55] |
| 30 | latin_bede+abbr_susp |  | 6.32 | - | - | - | - |
| 31 | italian_dante+verbose |  | 6.32 | - | - | - | - |
| 32 | armenian_classical+mark_edge | T  | 6.33 | - | - | - | - |
| 33 | italian_dante+mark_edge |  | 6.33 | 2.74 [2.18, 3.39] | 0.05 | 0.15 | 20 [1, 49] |
| 34 | greek_herodotus+none |  | 6.33 | 2.87 [2.41, 3.48] | 0.00 | 0.00 | 31 [7, 60] |
| 35 | gothic+alpha |  | 6.34 | 2.77 [2.22, 3.50] | 0.00 | 0.05 | 18 [3, 46] |
| 36 | mongolian_wiki+alpha | T (later text)  | 6.34 | - | - | - | - |
| 37 | italian_dante+abbr_susp |  | 6.35 | - | - | - | - |
| 38 | coptic_bohairic+alpha | T  | 6.36 | - | - | - | - |
| 39 | gothic+mark_type |  | 6.37 | - | - | - | - |
| 40 | latin_bede+abjad |  | 6.37 | - | - | - | - |

## Languages nearest to Voynich, 20,000 tokens (includes the shorter corpora)

| # | item | flags | D | boot D median [5%, 95%] | P(rank 1) | P(top 3) | boot rank median [5%, 95%] |
|---|---|---|---|---|---|---|---|
| 1 | hungarian_bible | (later text)  | 4.58 | 2.57 [2.18, 3.06] | 0.02 | 0.03 | 18 [7, 30] |
| 2 | latin_bede |  | 4.62 | 2.54 [2.09, 3.02] | 0.00 | 0.07 | 14 [3, 32] |
| 3 | geez | T  | 4.63 | 2.43 [1.97, 3.08] | 0.00 | 0.15 | 7 [2, 22] |
| 4 | mongolian_wiki | T (later text)  | 4.66 | 2.59 [2.12, 3.29] | 0.02 | 0.03 | 20 [5, 33] |
| 5 | greek_herodotus |  | 4.67 | 2.47 [2.04, 3.02] | 0.02 | 0.08 | 9 [2, 23] |
| 6 | old_georgian | T  | 4.71 | 2.52 [1.98, 3.06] | 0.02 | 0.12 | 13 [2, 32] |
| 7 | chinese_classical |  | 4.73 | 2.18 [1.56, 2.74] | 0.65 | 0.90 | 1 [1, 7] |
| 8 | greek_byzantine | T  | 4.74 | 2.38 [1.85, 2.93] | 0.08 | 0.40 | 5 [1, 20] |
| 9 | basque_1571 | (later text)  | 4.74 | 2.41 [1.95, 2.96] | 0.03 | 0.18 | 7 [2, 20] |
| 10 | korean_bible | (later text)  | 4.77 | 2.41 [1.93, 2.91] | 0.08 | 0.32 | 6 [1, 23] |
| 11 | sanskrit_vedic |  | 4.78 | 2.50 [2.02, 3.01] | 0.03 | 0.18 | 12 [2, 32] |
| 12 | italian_dante |  | 4.79 | 2.47 [2.05, 3.06] | 0.02 | 0.10 | 14 [2, 28] |
| 13 | ocs |  | 4.82 | 2.68 [2.23, 3.16] | 0.00 | 0.00 | 25 [6, 38] |
| 14 | old_french |  | 4.85 | 2.60 [2.13, 3.16] | 0.00 | 0.02 | 20 [5, 31] |
| 15 | old_norse |  | 4.88 | 2.61 [2.16, 3.11] | 0.00 | 0.00 | 20 [7, 32] |
| 16 | old_english |  | 4.91 | 2.61 [2.20, 3.21] | 0.00 | 0.02 | 20 [8, 35] |
| 17 | nahuatl_nt | (later text)  | 4.92 | 2.44 [2.05, 3.07] | 0.02 | 0.10 | 12 [2, 27] |
| 18 | malay_indonesian | (later text)  | 4.94 | 2.48 [1.99, 3.05] | 0.00 | 0.12 | 10 [3, 22] |
| 19 | kabyle_nt | (later text)  | 4.97 | 2.68 [2.31, 3.30] | 0.00 | 0.00 | 28 [14, 35] |
| 20 | syriac_peshitta | T  | 4.98 | 2.76 [2.41, 3.41] | 0.00 | 0.00 | 32 [17, 38] |
| 21 | greek_nt | T  | 5.00 | 2.54 [2.08, 3.02] | 0.00 | 0.07 | 13 [3, 33] |
| 22 | coptic_sahidic | T  | 5.01 | 2.73 [2.29, 3.27] | 0.00 | 0.00 | 29 [12, 39] |
| 23 | latin_caesar |  | 5.02 | 2.67 [2.15, 3.22] | 0.00 | 0.00 | 20 [6, 37] |
| 24 | hindi_bible | T (later text)  | 5.05 | 2.57 [2.17, 3.17] | 0.00 | 0.00 | 19 [8, 32] |
| 25 | vietnamese_bible | (later text)  | 5.05 | 2.59 [2.00, 3.16] | 0.00 | 0.00 | 19 [8, 28] |
| 26 | coptic_bohairic | T  | 5.06 | 2.72 [2.19, 3.35] | 0.00 | 0.02 | 27 [10, 39] |
| 27 | persian_shahnameh | T  | 5.07 | 2.82 [2.42, 3.32] | 0.00 | 0.00 | 35 [21, 38] |
| 28 | romani_nt | T (later text)  | 5.07 | 2.61 [2.13, 3.18] | 0.00 | 0.00 | 21 [7, 30] |
| 29 | gothic |  | 5.08 | 2.62 [2.21, 3.09] | 0.00 | 0.00 | 22 [8, 35] |
| 30 | hebrew_biblical | T  | 5.12 | 2.52 [2.05, 3.06] | 0.00 | 0.02 | 16 [4, 30] |
| 31 | german_luther | (later text)  | 5.14 | 2.51 [2.01, 3.06] | 0.02 | 0.07 | 14 [2, 29] |
| 32 | uyghur_ud | T (later text)  | 5.18 | 2.83 [2.37, 3.23] | 0.00 | 0.00 | 32 [15, 40] |
| 33 | tibetan_classical |  | 5.18 | 2.92 [2.54, 3.45] | 0.00 | 0.00 | 37 [31, 40] |
| 34 | armenian_classical | T  | 5.24 | 2.85 [2.43, 3.40] | 0.00 | 0.00 | 35 [24, 40] |
| 35 | kannada_bible | (later text)  | 5.25 | 2.75 [2.18, 3.24] | 0.00 | 0.00 | 30 [13, 38] |
| 36 | czech_kralice | (later text)  | 5.28 | 2.86 [2.49, 3.44] | 0.00 | 0.00 | 35 [26, 40] |
| 37 | arabic_quran | T  | 5.32 | 2.62 [2.06, 3.12] | 0.00 | 0.02 | 22 [5, 36] |
| 38 | italian_prose |  | 5.33 | 2.52 [2.12, 3.18] | 0.00 | 0.00 | 14 [5, 32] |
| 39 | turkish_bible | T (later text)  | 5.34 | 2.83 [2.37, 3.43] | 0.00 | 0.00 | 34 [21, 40] |
| 40 | old_east_slavic |  | 5.55 | 3.01 [2.57, 3.62] | 0.00 | 0.00 | 39 [33, 40] |
| 41 | akkadian |  | 5.94 | 3.66 [3.22, 3.97] | 0.00 | 0.00 | 41 [41, 41] |

mid-size same-language distances: latin_bede|latin_caesar 0.67, italian_dante|italian_prose 0.87, greek_nt|greek_herodotus 1.13, greek_nt|greek_byzantine 0.58, coptic_sahidic|coptic_bohairic 1.06; largest distance between the three Voynich 20k samples 0.41


# Secondary reading: family F8 left out

tau = 1.09: latin_bede|latin_caesar 0.39, italian_dante|italian_prose 0.39, greek_nt|greek_herodotus 1.09; median nearest-neighbour distance between different languages = 0.52

- positive_control_noF8_posthoc: top-1 0.878, top-3 0.927, same-language top-1 0.902, Voynich own rank 1, Voynich D own 0.10 / nearest other 1.62; misses: old_east_slavic (rank 2, nearest ocs), basque_1571 (rank 4, nearest latin_caesar), greek_nt (rank 5, nearest greek_byzantine), turkish_bible (rank 2, nearest mongolian_wiki), coptic_bohairic (rank 11, nearest mongolian_wiki)
- positive_control_posthoc_interleaved: top-1 0.683, top-3 0.805, same-language top-1 0.707, Voynich own rank 1, Voynich D own 0.43 / nearest other 3.40; misses: old_english (rank 7, nearest old_norse), old_norse (rank 3, nearest old_english), old_east_slavic (rank 3, nearest ocs), hungarian_bible (rank 3, nearest turkish_bible), basque_1571 (rank 3, nearest italian_prose), armenian_classical (rank 8, nearest czech_kralice), greek_nt (rank 4, nearest greek_byzantine), greek_herodotus (rank 7, nearest latin_caesar), coptic_bohairic (rank 12, nearest gothic), old_georgian (rank 6, nearest latin_caesar), kabyle_nt (rank 21, nearest greek_byzantine), italian_dante (rank 13, nearest gothic), italian_prose (rank 2, nearest gothic)
- positive_control_posthoc_interleaved_noF8: top-1 1.000, top-3 1.000, same-language top-1 1.000, Voynich own rank 1, Voynich D own 0.10 / nearest other 1.37; misses: 

## F8 left out: languages nearest to Voynich, full size

| # | item | flags | D | boot D median [5%, 95%] | P(rank 1) | P(top 3) | boot rank median [5%, 95%] |
|---|---|---|---|---|---|---|---|
| 1 | chinese_classical |  | 1.42 | 1.10 [1.05, 1.18] | 1.00 | 1.00 | 1 [1, 1] |
| 2 | greek_herodotus |  | 1.66 | 1.64 [1.61, 1.69] | 0.00 | 0.95 | 2 [2, 3] |
| 3 | latin_caesar |  | 1.70 | 1.67 [1.63, 1.71] | 0.00 | 0.22 | 4 [3, 6] |
| 4 | italian_prose |  | 1.73 | 1.67 [1.63, 1.70] | 0.00 | 0.33 | 4 [3, 6] |
| 5 | gothic |  | 1.74 | 1.69 [1.65, 1.75] | 0.00 | 0.03 | 6 [4, 9] |
| 6 | italian_dante |  | 1.77 | 1.75 [1.71, 1.79] | 0.00 | 0.00 | 11 [9, 14] |
| 7 | geez | T  | 1.79 | 1.72 [1.68, 1.76] | 0.00 | 0.00 | 9 [6, 11] |
| 8 | hebrew_biblical | T  | 1.81 | 1.69 [1.66, 1.72] | 0.00 | 0.08 | 6 [3, 8] |
| 9 | old_french |  | 1.83 | 1.78 [1.72, 1.83] | 0.00 | 0.00 | 14 [11, 17] |
| 10 | latin_bede |  | 1.83 | 1.81 [1.77, 1.87] | 0.00 | 0.00 | 17 [14, 18] |
| 11 | sanskrit_vedic |  | 1.88 | 1.81 [1.74, 1.88] | 0.00 | 0.00 | 16 [10, 19] |
| 12 | old_norse |  | 1.90 | 1.84 [1.80, 1.90] | 0.00 | 0.00 | 19 [17, 19] |
| 13 | basque_1571 | (later text)  | 1.99 | 1.71 [1.66, 1.74] | 0.00 | 0.00 | 8 [5, 9] |
| 14 | ocs |  | 1.99 | 1.96 [1.92, 2.01] | 0.00 | 0.00 | 22 [20, 23] |
| 15 | arabic_quran | T  | 2.02 | 1.77 [1.74, 1.82] | 0.00 | 0.00 | 13 [10, 17] |
| 16 | nahuatl_nt | (later text)  | 2.05 | 1.80 [1.75, 1.84] | 0.00 | 0.00 | 16 [11, 19] |
| 17 | greek_nt | T  | 2.06 | 1.78 [1.72, 1.83] | 0.00 | 0.00 | 14 [10, 17] |
| 18 | korean_bible | (later text)  | 2.06 | 1.67 [1.63, 1.77] | 0.00 | 0.37 | 5 [2, 13] |
| 19 | kannada_bible | (later text)  | 2.08 | 1.92 [1.87, 2.01] | 0.00 | 0.00 | 20 [20, 24] |
| 20 | mongolian_wiki | T (later text)  | 2.10 | 1.99 [1.94, 2.03] | 0.00 | 0.00 | 23 [21, 24] |
| 21 | german_luther | (later text)  | 2.12 | 1.77 [1.72, 1.82] | 0.00 | 0.02 | 13 [9, 17] |
| 22 | hungarian_bible | (later text)  | 2.14 | 1.99 [1.96, 2.04] | 0.00 | 0.00 | 24 [22, 24] |
| 23 | persian_shahnameh | T  | 2.21 | 2.12 [2.08, 2.18] | 0.00 | 0.00 | 29 [27, 31] |
| 24 | malay_indonesian | (later text)  | 2.22 | 1.76 [1.71, 1.81] | 0.00 | 0.00 | 11 [8, 17] |
| 25 | coptic_bohairic | T  | 2.27 | 2.05 [2.00, 2.12] | 0.00 | 0.00 | 25 [24, 29] |
| 26 | old_east_slavic |  | 2.28 | 2.24 [2.20, 2.31] | 0.00 | 0.00 | 34 [33, 34] |
| 27 | kabyle_nt | (later text)  | 2.29 | 2.10 [2.06, 2.15] | 0.00 | 0.00 | 28 [25, 30] |
| 28 | czech_kralice | (later text)  | 2.32 | 2.11 [2.06, 2.17] | 0.00 | 0.00 | 28 [25, 31] |
| 29 | armenian_classical | T  | 2.36 | 2.18 [2.14, 2.23] | 0.00 | 0.00 | 32 [31, 33] |
| 30 | romani_nt | T (later text)  | 2.39 | 1.94 [1.90, 1.99] | 0.00 | 0.00 | 21 [20, 23] |
| 31 | hindi_bible | T (later text)  | 2.45 | 2.09 [2.01, 2.17] | 0.00 | 0.00 | 26 [24, 31] |
| 32 | syriac_peshitta | T  | 2.46 | 2.22 [2.15, 2.28] | 0.00 | 0.00 | 33 [32, 34] |
| 33 | turkish_bible | T (later text)  | 2.48 | 2.12 [2.07, 2.16] | 0.00 | 0.00 | 29 [26, 31] |
| 34 | vietnamese_bible | (later text)  | 2.61 | 2.12 [2.07, 2.19] | 0.00 | 0.00 | 29 [26, 32] |
| 35 | tibetan_classical |  | 2.96 | 2.64 [2.56, 2.70] | 0.00 | 0.00 | 35 [35, 35] |

## F8 left out: language+transform pairs, full size (top 40)

| # | item | flags | D | boot D median [5%, 95%] | P(rank 1) | P(top 3) | boot rank median [5%, 95%] |
|---|---|---|---|---|---|---|---|
| 1 | latin_bede+alpha |  | 0.97 | 0.93 [0.90, 0.97] | 0.00 | 1.00 | 2 [2, 2] |
| 2 | chinese_classical+mark_edge |  | 0.99 | 0.78 [0.72, 0.84] | 1.00 | 1.00 | 1 [1, 1] |
| 3 | latin_caesar+alpha |  | 1.05 | 0.98 [0.96, 1.01] | 0.00 | 0.95 | 3 [3, 3] |
| 4 | chinese_classical+abjad |  | 1.26 | 1.08 [1.02, 1.15] | 0.00 | 0.00 | 5 [4, 6] |
| 5 | greek_herodotus+alpha |  | 1.28 | 1.26 [1.22, 1.29] | 0.00 | 0.00 | 8 [8, 10] |
| 6 | hindi_bible+mark_edge | T (later text)  | 1.34 | 1.26 [1.23, 1.31] | 0.00 | 0.00 | 9 [8, 10] |
| 7 | old_french+alpha |  | 1.34 | 1.28 [1.25, 1.32] | 0.00 | 0.00 | 10 [9, 11] |
| 8 | german_luther+mark_edge | (later text)  | 1.37 | 1.33 [1.29, 1.39] | 0.00 | 0.00 | 13 [11, 14] |
| 9 | romani_nt+mark_edge | T (later text)  | 1.38 | 1.33 [1.29, 1.37] | 0.00 | 0.00 | 12 [12, 14] |
| 10 | italian_prose+alpha |  | 1.38 | 1.30 [1.27, 1.33] | 0.00 | 0.00 | 11 [10, 12] |
| 11 | chinese_classical+mark_type |  | 1.39 | 1.06 [0.99, 1.16] | 0.00 | 0.05 | 4 [3, 6] |
| 12 | italian_dante+alpha |  | 1.39 | 1.36 [1.33, 1.40] | 0.00 | 0.00 | 15 [14, 16] |
| 13 | italian_prose+mark_edge |  | 1.40 | 1.40 [1.36, 1.46] | 0.00 | 0.00 | 17 [16, 18] |
| 14 | vietnamese_bible+mark_edge | (later text)  | 1.41 | 1.20 [1.15, 1.23] | 0.00 | 0.00 | 7 [7, 7] |
| 15 | chinese_classical+none |  | 1.42 | 1.10 [1.05, 1.18] | 0.00 | 0.00 | 6 [4, 6] |
| 16 | malay_indonesian+mark_edge | (later text)  | 1.43 | 1.37 [1.34, 1.41] | 0.00 | 0.00 | 16 [15, 16] |
| 17 | greek_nt+mark_edge | T  | 1.45 | 1.43 [1.39, 1.48] | 0.00 | 0.00 | 19 [18, 20] |
| 18 | italian_dante+mark_type |  | 1.47 | 1.44 [1.41, 1.49] | 0.00 | 0.00 | 20 [18, 20] |
| 19 | gothic+alpha |  | 1.48 | 1.42 [1.37, 1.48] | 0.00 | 0.00 | 18 [16, 21] |
| 20 | persian_shahnameh+verbose | T  | 1.48 | 1.35 [1.33, 1.38] | 0.00 | 0.00 | 14 [12, 17] |
| 21 | italian_dante+mark_edge |  | 1.49 | 1.48 [1.44, 1.54] | 0.00 | 0.00 | 21 [20, 21] |
| 22 | nahuatl_nt+mark_edge | (later text)  | 1.50 | - | - | - | - |
| 23 | italian_prose+mark_type |  | 1.51 | - | - | - | - |
| 24 | basque_1571+mark_edge | (later text)  | 1.53 | - | - | - | - |
| 25 | greek_herodotus+mark_type |  | 1.53 | - | - | - | - |
| 26 | chinese_classical+alpha |  | 1.57 | - | - | - | - |
| 27 | chinese_classical+abbr_susp |  | 1.61 | - | - | - | - |
| 28 | old_french+mark_edge |  | 1.64 | - | - | - | - |
| 29 | greek_herodotus+mark_edge |  | 1.64 | 1.59 [1.54, 1.65] | 0.00 | 0.00 | 23 [22, 23] |
| 30 | mongolian_wiki+alpha | T (later text)  | 1.65 | - | - | - | - |
| 31 | geez+alpha | T  | 1.65 | 1.58 [1.54, 1.60] | 0.00 | 0.00 | 22 [22, 23] |
| 32 | arabic_quran+mark_edge | T  | 1.66 | - | - | - | - |
| 33 | old_french+mark_type |  | 1.66 | - | - | - | - |
| 34 | greek_herodotus+none |  | 1.66 | 1.64 [1.61, 1.69] | 0.00 | 0.00 | 24 [24, 26] |
| 35 | gothic+mark_edge |  | 1.67 | - | - | - | - |
| 36 | gothic+mark_type |  | 1.68 | - | - | - | - |
| 37 | hebrew_biblical+mark_edge | T  | 1.68 | - | - | - | - |
| 38 | hebrew_biblical+alpha | T  | 1.69 | - | - | - | - |
| 39 | korean_bible+mark_edge | (later text)  | 1.70 | - | - | - | - |
| 40 | old_norse+mark_edge |  | 1.70 | - | - | - | - |

## F8 left out: alternate schemes, full size (bootstrap ranks among base languages plus alternates)

| # | item | flags | D | boot D median [5%, 95%] | P(rank 1) | P(top 3) | boot rank median [5%, 95%] |
|---|---|---|---|---|---|---|---|
| 1 | greek_nt__digraph | T  | 1.98 | 1.68 [1.65, 1.74] | 0.00 | 0.05 | 6 [3, 10] |
| 2 | hungarian_bible__folded | (later text)  | 2.02 | 1.87 [1.82, 1.91] | 0.00 | 0.00 | 21 [19, 22] |
| 3 | czech_kralice__folded | (later text)  | 2.22 | 1.99 [1.95, 2.04] | 0.00 | 0.00 | 26 [23, 27] |
| 4 | arabic_quran__abjad | T  | 2.31 | 2.13 [2.08, 2.18] | 0.00 | 0.00 | 33 [30, 35] |
| 5 | hebrew_biblical__abjad | T  | 2.43 | 2.33 [2.29, 2.38] | 0.00 | 0.00 | 39 [39, 39] |
| 6 | geez__fidel | T  | 2.92 | 2.86 [2.82, 2.90] | 0.00 | 0.00 | 41 [41, 41] |
| 7 | korean_bible__syllable | (later text)  | 3.55 | 3.37 [3.33, 3.41] | 0.00 | 0.00 | 43 [43, 43] |
| 8 | tibetan_classical__syllable_words |  | 3.61 | 3.18 [3.07, 3.26] | 0.00 | 0.00 | 42 [42, 42] |
| 9 | sanskrit_vedic__akshara |  | 3.93 | 3.88 [3.84, 3.92] | 0.00 | 0.00 | 44 [44, 44] |
| 10 | chinese_classical__hanzi |  | 4.88 | 4.72 [4.65, 4.80] | 0.00 | 0.00 | 45 [45, 45] |

## F8 left out: languages nearest to Voynich, 20,000 tokens

| # | item | flags | D | boot D median [5%, 95%] | P(rank 1) | P(top 3) | boot rank median [5%, 95%] |
|---|---|---|---|---|---|---|---|
| 1 | chinese_classical |  | 1.48 | 1.10 [1.00, 1.21] | 1.00 | 1.00 | 1 [1, 1] |
| 2 | greek_byzantine | T  | 1.63 | 1.56 [1.49, 1.63] | 0.00 | 0.98 | 2 [2, 2] |
| 3 | greek_herodotus |  | 1.73 | 1.73 [1.65, 1.80] | 0.00 | 0.00 | 9 [6, 13] |
| 4 | italian_prose |  | 1.76 | 1.71 [1.66, 1.78] | 0.00 | 0.00 | 9 [6, 11] |
| 5 | latin_caesar |  | 1.77 | 1.76 [1.69, 1.83] | 0.00 | 0.00 | 12 [10, 15] |
| 6 | hebrew_biblical | T  | 1.81 | 1.70 [1.67, 1.79] | 0.00 | 0.00 | 7 [6, 12] |
| 7 | old_georgian | T  | 1.82 | 1.81 [1.74, 1.90] | 0.00 | 0.00 | 17 [14, 23] |
| 8 | italian_dante |  | 1.83 | 1.82 [1.75, 1.90] | 0.00 | 0.00 | 19 [16, 21] |
| 9 | geez | T  | 1.83 | 1.77 [1.72, 1.85] | 0.00 | 0.00 | 14 [10, 18] |
| 10 | german_luther | (later text)  | 1.85 | 1.64 [1.57, 1.70] | 0.00 | 0.27 | 4 [3, 5] |
| 11 | basque_1571 | (later text)  | 1.85 | 1.70 [1.64, 1.76] | 0.00 | 0.00 | 7 [6, 9] |
| 12 | sanskrit_vedic |  | 1.85 | 1.81 [1.73, 1.89] | 0.00 | 0.00 | 18 [13, 22] |
| 13 | nahuatl_nt | (later text)  | 1.86 | 1.74 [1.69, 1.79] | 0.00 | 0.00 | 12 [6, 18] |
| 14 | malay_indonesian | (later text)  | 1.87 | 1.63 [1.58, 1.69] | 0.00 | 0.40 | 4 [3, 5] |
| 15 | korean_bible | (later text)  | 1.88 | 1.63 [1.58, 1.70] | 0.00 | 0.35 | 4 [3, 5] |
| 16 | old_french |  | 1.90 | 1.86 [1.77, 1.95] | 0.00 | 0.00 | 22 [20, 24] |
| 17 | old_english |  | 1.90 | 1.84 [1.76, 1.91] | 0.00 | 0.00 | 21 [15, 22] |
| 18 | gothic |  | 1.90 | 1.80 [1.74, 1.87] | 0.00 | 0.00 | 16 [12, 19] |
| 19 | latin_bede |  | 1.94 | 1.93 [1.86, 2.01] | 0.00 | 0.00 | 25 [23, 26] |
| 20 | greek_nt | T  | 1.95 | 1.74 [1.69, 1.79] | 0.00 | 0.00 | 11 [7, 13] |
| 21 | arabic_quran | T  | 1.97 | 1.75 [1.69, 1.81] | 0.00 | 0.00 | 11 [7, 17] |
| 22 | romani_nt | T (later text)  | 2.00 | 1.79 [1.73, 1.85] | 0.00 | 0.00 | 15 [11, 19] |
| 23 | kannada_bible | (later text)  | 2.02 | 1.91 [1.85, 1.96] | 0.00 | 0.00 | 24 [21, 26] |
| 24 | old_norse |  | 2.02 | 1.95 [1.87, 2.02] | 0.00 | 0.00 | 26 [24, 26] |
| 25 | ocs |  | 2.08 | 2.06 [1.97, 2.12] | 0.00 | 0.00 | 30 [28, 32] |
| 26 | mongolian_wiki | T (later text)  | 2.10 | 2.04 [1.96, 2.11] | 0.00 | 0.00 | 29 [28, 30] |
| 27 | hungarian_bible | (later text)  | 2.10 | 2.02 [1.97, 2.08] | 0.00 | 0.00 | 28 [27, 30] |
| 28 | hindi_bible | T (later text)  | 2.10 | 1.84 [1.76, 1.89] | 0.00 | 0.00 | 20 [14, 23] |
| 29 | uyghur_ud | T (later text)  | 2.11 | 2.06 [1.99, 2.16] | 0.00 | 0.00 | 31 [29, 33] |
| 30 | coptic_bohairic | T  | 2.13 | 2.00 [1.94, 2.07] | 0.00 | 0.00 | 27 [27, 29] |
| 31 | coptic_sahidic | T  | 2.15 | 2.11 [2.03, 2.19] | 0.00 | 0.00 | 34 [31, 35] |
| 32 | kabyle_nt | (later text)  | 2.21 | 2.08 [2.03, 2.14] | 0.00 | 0.00 | 32 [30, 34] |
| 33 | czech_kralice | (later text)  | 2.24 | 2.12 [2.05, 2.19] | 0.00 | 0.00 | 34 [32, 35] |
| 34 | persian_shahnameh | T  | 2.27 | 2.22 [2.13, 2.30] | 0.00 | 0.00 | 36 [36, 38] |
| 35 | turkish_bible | T (later text)  | 2.32 | 2.10 [2.03, 2.17] | 0.00 | 0.00 | 33 [31, 35] |
| 36 | vietnamese_bible | (later text)  | 2.32 | 1.87 [1.77, 1.95] | 0.00 | 0.00 | 23 [12, 25] |
| 37 | old_east_slavic |  | 2.38 | 2.35 [2.27, 2.45] | 0.00 | 0.00 | 39 [39, 40] |
| 38 | armenian_classical | T  | 2.39 | 2.23 [2.16, 2.30] | 0.00 | 0.00 | 38 [36, 38] |
| 39 | syriac_peshitta | T  | 2.39 | 2.23 [2.15, 2.30] | 0.00 | 0.00 | 37 [36, 38] |
| 40 | tibetan_classical |  | 2.79 | 2.42 [2.34, 2.46] | 0.00 | 0.00 | 40 [39, 40] |
| 41 | akkadian |  | 3.76 | 3.20 [2.87, 3.51] | 0.00 | 0.00 | 41 [41, 41] |

mid-size same-language distances (F8 left out): latin_bede|latin_caesar 0.43, italian_dante|italian_prose 0.39, greek_nt|greek_herodotus 0.92, greek_nt|greek_byzantine 0.51, coptic_sahidic|coptic_bohairic 1.12; largest distance between the three Voynich 20k samples 0.08


## F8 left out: share of D^2 by family, fifteen nearest pairs

| item | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F9 |
|---|---|---|---|---|---|---|---|---|
| latin_bede+alpha | 0.07 | 0.03 | 0.53 | 0.21 | 0.04 | 0.00 | 0.03 | 0.09 |
| chinese_classical+mark_edge | 0.18 | 0.21 | 0.02 | 0.06 | 0.00 | 0.00 | 0.00 | 0.52 |
| latin_caesar+alpha | 0.07 | 0.03 | 0.46 | 0.22 | 0.09 | 0.00 | 0.08 | 0.06 |
| chinese_classical+abjad | 0.02 | 0.04 | 0.12 | 0.29 | 0.01 | 0.02 | 0.07 | 0.42 |
| greek_herodotus+alpha | 0.13 | 0.10 | 0.22 | 0.39 | 0.07 | 0.04 | 0.03 | 0.01 |
| hindi_bible+mark_edge | 0.40 | 0.06 | 0.03 | 0.32 | 0.05 | 0.02 | 0.07 | 0.05 |
| old_french+alpha | 0.21 | 0.26 | 0.04 | 0.30 | 0.05 | 0.03 | 0.07 | 0.04 |
| german_luther+mark_edge | 0.30 | 0.20 | 0.08 | 0.35 | 0.01 | 0.00 | 0.03 | 0.03 |
| romani_nt+mark_edge | 0.26 | 0.16 | 0.12 | 0.34 | 0.03 | 0.01 | 0.04 | 0.04 |
| italian_prose+alpha | 0.11 | 0.14 | 0.12 | 0.35 | 0.10 | 0.05 | 0.07 | 0.05 |
| chinese_classical+mark_type | 0.10 | 0.14 | 0.01 | 0.01 | 0.06 | 0.05 | 0.12 | 0.51 |
| italian_dante+alpha | 0.20 | 0.28 | 0.05 | 0.31 | 0.06 | 0.06 | 0.03 | 0.02 |
| italian_prose+mark_edge | 0.31 | 0.26 | 0.16 | 0.24 | 0.00 | 0.00 | 0.00 | 0.03 |
| vietnamese_bible+mark_edge | 0.32 | 0.03 | 0.01 | 0.23 | 0.10 | 0.00 | 0.12 | 0.20 |
| chinese_classical+none | 0.05 | 0.08 | 0.02 | 0.15 | 0.06 | 0.05 | 0.11 | 0.49 |

## F8 left out: D to Voynich by transform

| language | none | abbr_trunc | abbr_susp | verbose | naibbe | alpha | mark_edge | mark_type | abjad |
|---|---|---|---|---|---|---|---|---|---|
| latin_bede | 1.83 | 2.47 | 2.11 | 2.66 | 2.33 | **0.97** | 1.97 | 1.81 | 2.10 |
| chinese_classical | 1.42 | 1.74 | 1.61 | 1.93 | 2.59 | 1.57 | **0.99** | 1.39 | 1.26 |
| latin_caesar | 1.70 | 2.44 | 1.92 | 2.66 | 2.25 | **1.05** | 1.78 | 1.72 | 2.02 |
| greek_herodotus | 1.66 | 2.28 | 1.94 | 2.42 | 2.30 | **1.28** | 1.64 | 1.53 | 2.09 |
| hindi_bible | 2.45 | 2.75 | 2.58 | 2.65 | 2.32 | 2.42 | **1.34** | 2.32 | 2.81 |
| old_french | 1.83 | 2.27 | 2.06 | 1.83 | 2.22 | **1.34** | 1.64 | 1.66 | 2.21 |
| german_luther | 2.12 | 2.42 | 2.37 | 2.46 | 2.26 | 2.07 | **1.37** | 2.07 | 2.23 |
| romani_nt | 2.39 | 2.69 | 2.46 | 2.78 | 2.29 | 2.28 | **1.38** | 2.31 | 2.55 |
| italian_prose | 1.73 | 2.28 | 1.84 | 2.13 | 2.33 | **1.38** | 1.40 | 1.51 | 2.23 |
| italian_dante | 1.77 | 2.23 | 1.91 | 1.81 | 2.34 | **1.39** | 1.49 | 1.47 | 2.34 |
| vietnamese_bible | 2.61 | 2.67 | 2.77 | 2.69 | 2.40 | 2.68 | **1.41** | 2.57 | 2.45 |
| malay_indonesian | 2.22 | 2.44 | 2.28 | 3.06 | 2.35 | 2.26 | **1.43** | 2.21 | 2.50 |
| greek_nt | 2.06 | 2.54 | 2.32 | 2.61 | 2.30 | 1.81 | **1.45** | 1.96 | 2.26 |
| gothic | 1.74 | 2.26 | 1.95 | 2.34 | 2.25 | **1.48** | 1.67 | 1.68 | 2.09 |
| persian_shahnameh | 2.21 | 2.57 | 2.45 | **1.48** | 2.23 | 1.76 | 1.91 | 1.99 | 2.21 |
| nahuatl_nt | 2.05 | 2.24 | 2.10 | 3.73 | 2.25 | 2.12 | **1.50** | 2.09 | 2.08 |
| basque_1571 | 1.99 | 2.42 | 2.19 | 2.77 | 2.27 | 1.80 | **1.53** | 1.92 | 2.31 |
| mongolian_wiki | 2.10 | 2.34 | 2.25 | 2.53 | 2.28 | **1.65** | 1.99 | 2.05 | 2.37 |
| geez | 1.79 | 2.13 | 2.04 | 2.66 | 2.19 | **1.65** | 1.84 | 1.73 | 2.32 |
| arabic_quran | 2.02 | 2.27 | 2.18 | 3.30 | 2.18 | 2.21 | **1.66** | 2.09 | 2.38 |
| hebrew_biblical | 1.81 | 2.22 | 1.99 | 2.64 | 2.45 | 1.69 | **1.68** | 1.79 | 2.22 |
| korean_bible | 2.06 | 2.62 | 2.28 | 2.94 | 2.31 | 2.17 | **1.70** | 2.15 | 2.55 |
| old_norse | 1.90 | 2.35 | 2.14 | 1.84 | 2.30 | 1.77 | **1.70** | 1.77 | 2.19 |
| kabyle_nt | 2.29 | 2.70 | 2.48 | 2.68 | 2.29 | 2.22 | **1.78** | 2.24 | 2.67 |
| tibetan_classical | 2.96 | 3.12 | 3.05 | 2.82 | 2.33 | 2.88 | **1.79** | 2.79 | 2.85 |
| coptic_bohairic | 2.27 | 2.42 | 2.36 | 2.74 | 2.28 | 1.91 | **1.80** | 2.17 | 2.56 |
| sanskrit_vedic | 1.88 | 2.46 | 2.29 | 2.48 | 2.20 | **1.83** | 1.87 | 1.90 | 2.34 |
| hungarian_bible | 2.14 | 2.43 | 2.23 | 2.82 | 2.36 | 1.89 | **1.84** | 2.05 | 2.24 |
| ocs | 1.99 | 2.46 | 2.30 | 2.47 | 2.36 | 1.97 | 2.03 | **1.87** | 2.56 |
| turkish_bible | 2.48 | 2.67 | 2.57 | 3.09 | 2.38 | 2.26 | **1.87** | 2.40 | 2.61 |
| armenian_classical | 2.36 | 2.61 | 2.43 | 2.51 | 2.20 | 1.92 | **1.88** | 2.05 | 2.48 |
| syriac_peshitta | 2.46 | 2.81 | 2.67 | 2.02 | 2.22 | 2.03 | **1.89** | 2.21 | 2.46 |
| czech_kralice | 2.32 | 2.70 | 2.49 | 2.45 | 2.37 | 2.20 | **1.90** | 2.16 | 2.61 |
| kannada_bible | 2.08 | 2.46 | 2.19 | 3.89 | 2.35 | 1.98 | **1.94** | 2.14 | 2.13 |
| old_east_slavic | 2.28 | 2.57 | 2.46 | 2.25 | 2.33 | 2.10 | 2.25 | **2.03** | 2.68 |

mean D over languages by transform: none 2.09, abbr_trunc 2.46, abbr_susp 2.27, verbose 2.58, naibbe 2.30, alpha 1.89, mark_edge 1.69, mark_type 1.99, abjad 2.34

F8 left out, D between schemes: arabic_quran__abjad 1.44, hebrew_biblical__abjad 1.58, geez__fidel 1.93, sanskrit_vedic__akshara 3.03, chinese_classical__hanzi 4.67, korean_bible__syllable 2.53, czech_kralice__folded 0.46, greek_nt__digraph 0.26, tibetan_classical__syllable_words 0.86, hungarian_bible__folded 0.40

# Pre-stated distance, continued

## Best transform per language (D to Voynich, full size)

| language | none | abbr_trunc | abbr_susp | verbose | naibbe | alpha | mark_edge | mark_type | abjad |
|---|---|---|---|---|---|---|---|---|---|
| greek_nt | 6.57 | 6.78 | 6.65 | 6.74 | 6.69 | 6.46 | **5.90** | 6.55 | 6.73 |
| syriac_peshitta | 6.63 | 6.85 | 6.71 | 6.50 | 6.64 | 6.51 | **5.93** | 6.56 | 6.63 |
| hungarian_bible | 6.15 | 6.67 | 6.18 | 6.39 | 6.71 | 6.08 | **6.05** | 6.13 | 6.18 |
| latin_bede | 6.24 | 6.75 | 6.32 | 6.50 | 6.71 | 6.18 | **6.12** | 6.23 | 6.37 |
| italian_dante | 6.32 | 6.56 | 6.35 | 6.32 | 6.70 | **6.12** | 6.33 | 6.25 | 6.56 |
| greek_herodotus | 6.33 | 6.64 | 6.41 | 6.55 | 6.64 | 6.27 | **6.12** | 6.31 | 6.56 |
| sanskrit_vedic | 6.58 | 6.77 | 6.69 | 6.75 | 6.68 | 6.57 | **6.16** | 6.59 | 6.86 |
| geez | 6.18 | 6.56 | 6.24 | 6.46 | 6.67 | 6.18 | 6.32 | **6.16** | 6.79 |
| vietnamese_bible | 6.75 | 6.81 | 6.80 | 6.78 | 6.76 | 6.81 | **6.20** | 6.74 | 6.72 |
| mongolian_wiki | 6.45 | 6.71 | 6.50 | 6.59 | 6.74 | 6.34 | **6.23** | 6.44 | 6.54 |
| persian_shahnameh | 6.48 | 6.67 | 6.55 | 6.29 | 6.65 | **6.28** | 6.39 | 6.41 | 6.48 |
| ocs | 6.42 | 6.71 | 6.51 | 6.56 | 6.75 | 6.46 | **6.30** | 6.39 | 6.56 |
| armenian_classical | 6.73 | 6.63 | 6.75 | 6.78 | 6.70 | 6.57 | **6.33** | 6.64 | 6.69 |
| gothic | 6.38 | 6.65 | 6.44 | 6.55 | 6.59 | **6.34** | 6.42 | 6.37 | 6.49 |
| coptic_bohairic | 6.50 | 6.79 | 6.53 | 6.66 | 6.67 | **6.36** | 6.83 | 6.47 | 6.45 |
| chinese_classical | 6.50 | 6.57 | 6.53 | 6.61 | 6.78 | 6.53 | **6.37** | 6.49 | 6.44 |
| latin_caesar | 6.63 | 6.65 | 6.68 | 6.91 | 6.67 | **6.40** | 6.58 | 6.63 | 6.86 |
| italian_prose | 6.56 | 6.69 | 6.59 | 6.66 | 6.73 | 6.55 | **6.42** | 6.51 | 6.74 |
| turkish_bible | 6.61 | 6.75 | 6.64 | 6.84 | 6.70 | 6.61 | **6.46** | 6.58 | 6.83 |
| korean_bible | **6.47** | 6.85 | 6.53 | 6.77 | 6.70 | 6.50 | 6.51 | 6.49 | 6.62 |
| nahuatl_nt | 6.57 | 6.65 | 6.58 | 7.19 | 6.75 | 6.57 | **6.49** | 6.58 | 6.61 |
| kannada_bible | 6.58 | 6.64 | 6.61 | 7.27 | 6.72 | **6.54** | 6.71 | 6.60 | 6.61 |
| kabyle_nt | 6.59 | 6.72 | 6.66 | 6.72 | 6.64 | 6.66 | 6.63 | **6.58** | 6.74 |
| german_luther | 6.86 | 6.81 | 6.93 | 6.96 | 6.69 | 6.86 | **6.59** | 6.84 | 6.75 |
| old_east_slavic | 7.34 | 7.03 | 7.39 | 7.33 | **6.59** | 7.24 | 7.51 | 7.27 | 7.11 |
| malay_indonesian | 6.74 | 6.73 | 6.76 | 7.03 | 6.69 | 6.74 | **6.59** | 6.74 | 6.86 |
| arabic_quran | 6.70 | **6.61** | 6.74 | 7.14 | 6.66 | 6.73 | 6.88 | 6.72 | 6.81 |
| basque_1571 | 6.74 | 6.78 | 6.80 | 6.98 | 6.71 | 6.65 | 6.72 | 6.72 | **6.62** |
| old_french | 6.69 | 6.66 | 6.75 | 6.69 | 6.75 | **6.64** | 6.79 | 6.65 | 6.80 |
| hindi_bible | 6.68 | 6.87 | 6.73 | 6.75 | 6.72 | 6.65 | 6.78 | **6.64** | 6.89 |
| hebrew_biblical | 6.91 | **6.65** | 6.96 | 7.15 | 6.80 | 6.96 | 7.17 | 6.91 | 6.92 |
| tibetan_classical | 6.95 | 7.01 | 6.99 | 6.90 | **6.66** | 6.90 | 6.79 | 6.89 | 6.87 |
| romani_nt | 6.97 | 6.78 | 6.99 | 7.10 | **6.69** | 6.86 | 6.76 | 6.95 | 6.91 |
| czech_kralice | 6.79 | 6.83 | 6.84 | 6.83 | 6.74 | 6.75 | 6.81 | **6.74** | 6.76 |
| old_norse | 6.84 | 6.83 | 6.90 | 6.82 | 6.86 | 6.79 | 6.96 | 6.81 | **6.77** |

mean D over languages by transform: none 6.61, abbr_trunc 6.73, abbr_susp 6.66, verbose 6.77, naibbe 6.70, alpha 6.56, mark_edge 6.52, mark_type 6.59, abjad 6.69

## Romanization and script sensitivity

| corpus | size | primary scheme | alternate scheme | D between schemes | D to Voynich primary -> alternate | rank primary -> alternate | script-dominated |
|---|---|---|---|---|---|---|---|
| arabic_quran | full | arabic_vocalized | arabic_abjad | 1.56 | 6.70 -> 7.10 | 24 -> 34 of 35 | True |
| hebrew_biblical | full | hebrew_vocalized | hebrew_abjad | 1.56 | 6.91 -> 6.68 | 32 -> 22 of 35 | True |
| geez | full | ethiopic_phonemic | ethiopic_syllabic | 1.86 | 6.18 -> 6.88 | 2 -> 31 of 35 | True |
| sanskrit_vedic | full | iast_phonemic | iast_syllabic | 2.87 | 6.58 -> 7.27 | 17 -> 34 of 35 | True |
| chinese_classical | full | pinyin | hanzi | 4.41 | 6.50 -> 7.61 | 11 -> 35 of 35 | True |
| korean_bible | full | hangul_jamo | hangul_syllabic | 2.42 | 6.47 -> 7.33 | 9 -> 34 of 35 | True |
| tibetan_classical | full | tibetan | tibetan_syllables | 0.82 | 6.95 -> 7.16 | 33 -> 34 of 35 | True |
| greek_nt | full | greek | greek_digraph | 0.27 | 6.57 -> 6.61 | 15 -> 19 of 35 | False |
| hungarian_bible | full | latin | letters_bare | 0.56 | 6.15 -> 6.46 | 1 -> 8 of 35 | False |
| czech_kralice | full | latin | letters_bare | 0.45 | 6.79 -> 6.64 | 29 -> 22 of 35 | False |

## Leave one family out: five nearest languages (full size)

- without F1 glyph entropy level (raw): hungarian_bible 6.45, geez 6.49, latin_bede 6.57, italian_dante 6.66, greek_herodotus 6.67
- without F2 glyph ordering constraint (vs glyph shuffle): hungarian_bible 6.48, geez 6.51, latin_bede 6.54, italian_dante 6.63, greek_herodotus 6.66
- without F3 word length: hungarian_bible 6.49, geez 6.53, latin_bede 6.58, greek_herodotus 6.69, italian_dante 6.69
- without F4 positional rigidity and affix concentration (vs glyph shuffle): hungarian_bible 6.44, geez 6.47, latin_bede 6.55, italian_dante 6.61, greek_herodotus 6.66
- without F5 next-word conditional entropy (ratio to within-page shuffle): hungarian_bible 6.50, geez 6.53, latin_bede 6.62, italian_dante 6.69, greek_herodotus 6.71
- without F6 top-50 word MI decay (excess over within-page shuffle): hungarian_bible 6.50, geez 6.55, latin_bede 6.62, italian_dante 6.69, greek_herodotus 6.71
- without F7 repeated n-grams (lift over within-page shuffle): hungarian_bible 6.49, geez 6.54, latin_bede 6.62, italian_dante 6.69, greek_herodotus 6.71
- without F8 hapax by line position (vs within-page shuffle): chinese_classical 1.42, greek_herodotus 1.66, latin_caesar 1.70, italian_prose 1.73, gothic 1.74
- without F9 vocabulary at equal size (raw): hungarian_bible 6.52, geez 6.54, latin_bede 6.61, italian_dante 6.70, greek_herodotus 6.72

## Where the distance comes from: share of D^2 by family, ten nearest languages

| language | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | F9 |
|---|---|---|---|---|---|---|---|---|---|
| hungarian_bible | 0.02 | 0.01 | 0.01 | 0.03 | 0.01 | 0.01 | 0.01 | 0.89 | 0.00 |
| geez | 0.02 | 0.01 | 0.01 | 0.02 | 0.01 | 0.00 | 0.00 | 0.93 | 0.00 |
| latin_bede | 0.02 | 0.02 | 0.01 | 0.02 | 0.00 | 0.00 | 0.00 | 0.92 | 0.00 |
| italian_dante | 0.01 | 0.02 | 0.00 | 0.03 | 0.00 | 0.00 | 0.00 | 0.93 | 0.00 |
| greek_herodotus | 0.01 | 0.02 | 0.01 | 0.02 | 0.00 | 0.00 | 0.00 | 0.94 | 0.00 |
| gothic | 0.01 | 0.02 | 0.01 | 0.02 | 0.00 | 0.00 | 0.00 | 0.93 | 0.00 |
| ocs | 0.04 | 0.01 | 0.01 | 0.02 | 0.00 | 0.00 | 0.00 | 0.91 | 0.00 |
| mongolian_wiki | 0.02 | 0.02 | 0.01 | 0.03 | 0.01 | 0.00 | 0.01 | 0.91 | 0.00 |
| korean_bible | 0.02 | 0.00 | 0.01 | 0.01 | 0.02 | 0.00 | 0.02 | 0.91 | 0.00 |
| persian_shahnameh | 0.03 | 0.03 | 0.00 | 0.03 | 0.00 | 0.00 | 0.00 | 0.90 | 0.00 |

## Feature values (full size)

| corpus | h1 | h2 | h3 | h2_order | h3_order | wl_mean | wl_sd | rigid_lift | pre_lift | suf_lift | nwce_ratio | mi1_excess | mi2_excess | mi35_excess | rep2_lift | rep3_lift | hap_li | hap_lf | ttr | hapax |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **voynich_running** | 3.981 | 2.590 | 2.387 | 0.688 | 0.666 | 4.263 | 1.546 | 0.258 | 0.390 | 0.644 | 0.971 | 0.064 | 0.009 | 0.005 | 0.043 | 0.008 | 0.089 | 0.090 | 0.201 | 0.680 |
| hungarian_bible | 4.483 | 3.747 | 2.976 | 0.858 | 0.719 | 5.081 | 3.121 | 0.035 | 0.259 | 0.254 | 0.868 | 0.367 | 0.102 | 0.027 | 0.235 | 0.206 | 0.004 | 0.010 | 0.199 | 0.574 |
| geez | 4.348 | 3.597 | 2.937 | 0.840 | 0.715 | 6.423 | 2.195 | 0.044 | 0.385 | 0.250 | 0.890 | 0.068 | 0.017 | 0.007 | 0.181 | 0.067 | -0.002 | 0.012 | 0.330 | 0.661 |
| latin_bede | 3.944 | 3.475 | 3.067 | 0.890 | 0.798 | 6.085 | 2.877 | 0.018 | 0.195 | 0.365 | 0.939 | 0.070 | 0.017 | 0.004 | 0.103 | 0.024 | 0.009 | 0.002 | 0.305 | 0.652 |
| italian_dante | 4.012 | 3.383 | 3.048 | 0.863 | 0.800 | 3.924 | 2.233 | 0.038 | 0.216 | 0.251 | 0.909 | 0.301 | 0.045 | 0.008 | 0.116 | 0.062 | 0.009 | -0.000 | 0.186 | 0.616 |
| greek_herodotus | 4.049 | 3.432 | 3.051 | 0.860 | 0.783 | 5.188 | 2.871 | 0.017 | 0.228 | 0.429 | 0.914 | 0.193 | 0.059 | 0.010 | 0.113 | 0.044 | 0.012 | -0.003 | 0.257 | 0.678 |
| gothic | 3.988 | 3.392 | 2.914 | 0.868 | 0.769 | 5.205 | 2.697 | 0.033 | 0.225 | 0.304 | 0.909 | 0.193 | 0.060 | 0.016 | 0.169 | 0.104 | -0.002 | 0.005 | 0.192 | 0.600 |
| ocs | 4.822 | 3.921 | 3.327 | 0.830 | 0.756 | 4.713 | 2.790 | 0.049 | 0.198 | 0.283 | 0.950 | 0.096 | 0.037 | 0.009 | 0.123 | 0.055 | 0.004 | 0.002 | 0.313 | 0.692 |
| mongolian_wiki | 4.468 | 3.761 | 3.092 | 0.871 | 0.753 | 5.816 | 2.361 | 0.041 | 0.183 | 0.249 | 0.860 | 0.093 | 0.019 | 0.005 | 0.244 | 0.100 | 0.001 | 0.004 | 0.264 | 0.584 |
| korean_bible | 4.741 | 3.519 | 2.789 | 0.760 | 0.648 | 5.947 | 2.414 | 0.033 | 0.252 | 0.429 | 0.811 | 0.133 | 0.047 | 0.027 | 0.370 | 0.222 | 0.006 | -0.001 | 0.252 | 0.533 |
| persian_shahnameh | 4.175 | 3.775 | 3.320 | 0.924 | 0.848 | 3.493 | 1.572 | 0.117 | 0.089 | 0.263 | 0.909 | 0.178 | 0.038 | 0.013 | 0.187 | 0.081 | 0.003 | 0.003 | 0.133 | 0.491 |
| chinese_classical | 4.360 | 2.673 | 2.187 | 0.650 | 0.575 | 4.010 | 1.142 | 0.449 | 0.374 | 0.504 | 0.915 | 0.184 | 0.054 | 0.023 | 0.142 | 0.177 | 0.001 | -0.001 | 0.036 | 0.286 |
| coptic_bohairic | 4.290 | 3.590 | 2.902 | 0.857 | 0.722 | 5.337 | 2.598 | 0.011 | 0.279 | 0.227 | 0.819 | 0.325 | 0.165 | 0.037 | 0.291 | 0.232 | 0.002 | 0.003 | 0.226 | 0.581 |
| italian_prose | 3.977 | 3.333 | 2.911 | 0.856 | 0.769 | 4.585 | 2.669 | 0.035 | 0.240 | 0.294 | 0.895 | 0.278 | 0.044 | 0.009 | 0.159 | 0.082 | -0.007 | 0.005 | 0.153 | 0.564 |
| nahuatl_nt | 4.006 | 2.873 | 2.340 | 0.735 | 0.618 | 6.707 | 3.956 | 0.027 | 0.372 | 0.467 | 0.830 | 0.494 | 0.129 | 0.029 | 0.248 | 0.301 | 0.003 | -0.001 | 0.134 | 0.534 |
| greek_nt | 4.044 | 3.380 | 2.907 | 0.852 | 0.755 | 4.953 | 2.674 | 0.043 | 0.231 | 0.423 | 0.833 | 0.363 | 0.146 | 0.028 | 0.292 | 0.270 | 0.001 | 0.000 | 0.164 | 0.517 |
| kannada_bible | 4.423 | 3.269 | 2.562 | 0.751 | 0.615 | 7.792 | 3.701 | 0.044 | 0.163 | 0.416 | 0.838 | 0.191 | 0.078 | 0.040 | 0.261 | 0.142 | 0.003 | -0.001 | 0.298 | 0.633 |
| sanskrit_vedic | 4.403 | 3.607 | 3.124 | 0.833 | 0.762 | 5.459 | 2.474 | 0.059 | 0.145 | 0.409 | 0.879 | 0.124 | 0.063 | 0.041 | 0.186 | 0.135 | 0.003 | -0.002 | 0.309 | 0.649 |
| kabyle_nt | 4.308 | 3.667 | 3.021 | 0.869 | 0.754 | 4.813 | 2.626 | 0.014 | 0.190 | 0.316 | 0.821 | 0.477 | 0.175 | 0.022 | 0.263 | 0.238 | 0.005 | -0.001 | 0.179 | 0.577 |
| turkish_bible | 4.358 | 3.619 | 2.907 | 0.855 | 0.717 | 6.092 | 2.787 | 0.027 | 0.175 | 0.199 | 0.803 | 0.122 | 0.076 | 0.017 | 0.392 | 0.265 | 0.005 | 0.000 | 0.225 | 0.494 |
| latin_caesar | 3.989 | 3.444 | 2.935 | 0.872 | 0.757 | 6.105 | 2.893 | 0.014 | 0.212 | 0.414 | 0.918 | 0.083 | 0.020 | 0.007 | 0.144 | 0.035 | -0.006 | 0.002 | 0.238 | 0.584 |
| syriac_peshitta | 4.014 | 3.724 | 3.228 | 0.941 | 0.839 | 4.113 | 1.466 | 0.079 | 0.121 | 0.330 | 0.826 | 0.202 | 0.100 | 0.033 | 0.321 | 0.226 | 0.008 | -0.003 | 0.190 | 0.492 |
| hindi_bible | 4.520 | 3.394 | 2.656 | 0.786 | 0.675 | 4.043 | 1.885 | 0.126 | 0.190 | 0.309 | 0.786 | 0.530 | 0.211 | 0.069 | 0.303 | 0.340 | 0.000 | 0.001 | 0.083 | 0.406 |
| old_french | 4.031 | 3.487 | 3.081 | 0.882 | 0.808 | 4.093 | 2.192 | 0.112 | 0.158 | 0.286 | 0.908 | 0.216 | 0.050 | 0.012 | 0.160 | 0.092 | -0.008 | 0.003 | 0.177 | 0.589 |
| arabic_quran | 4.145 | 3.234 | 2.685 | 0.791 | 0.679 | 7.455 | 2.657 | 0.008 | 0.403 | 0.400 | 0.791 | 0.171 | 0.071 | 0.020 | 0.314 | 0.197 | -0.003 | -0.000 | 0.278 | 0.645 |
| armenian_classical | 4.403 | 3.727 | 3.063 | 0.867 | 0.753 | 4.638 | 2.621 | 0.036 | 0.136 | 0.123 | 0.865 | 0.315 | 0.101 | 0.031 | 0.260 | 0.218 | -0.003 | 0.001 | 0.171 | 0.521 |
| basque_1571 | 3.987 | 3.342 | 2.830 | 0.849 | 0.739 | 6.161 | 2.603 | 0.033 | 0.223 | 0.365 | 0.849 | 0.215 | 0.084 | 0.024 | 0.309 | 0.209 | 0.002 | -0.005 | 0.178 | 0.492 |
| malay_indonesian | 3.965 | 3.151 | 2.650 | 0.810 | 0.703 | 5.868 | 2.618 | 0.015 | 0.300 | 0.372 | 0.802 | 0.344 | 0.099 | 0.031 | 0.342 | 0.357 | 0.004 | -0.005 | 0.094 | 0.377 |
| vietnamese_bible | 4.693 | 3.271 | 2.473 | 0.739 | 0.623 | 4.057 | 1.093 | 0.321 | 0.298 | 0.301 | 0.742 | 0.528 | 0.205 | 0.045 | 0.337 | 0.356 | -0.002 | 0.003 | 0.047 | 0.249 |
| czech_kralice | 4.719 | 3.894 | 3.190 | 0.843 | 0.735 | 4.489 | 2.466 | 0.032 | 0.230 | 0.184 | 0.856 | 0.219 | 0.086 | 0.028 | 0.296 | 0.212 | 0.003 | -0.005 | 0.171 | 0.500 |
| old_norse | 4.505 | 3.774 | 3.083 | 0.866 | 0.752 | 4.269 | 2.160 | 0.076 | 0.170 | 0.290 | 0.909 | 0.221 | 0.097 | 0.024 | 0.153 | 0.100 | 0.001 | -0.007 | 0.177 | 0.599 |
| german_luther | 4.126 | 3.367 | 2.705 | 0.842 | 0.712 | 4.547 | 2.195 | 0.058 | 0.230 | 0.389 | 0.832 | 0.387 | 0.155 | 0.045 | 0.289 | 0.310 | -0.008 | -0.000 | 0.096 | 0.405 |
| hebrew_biblical | 4.633 | 3.629 | 2.808 | 0.799 | 0.647 | 6.287 | 2.223 | 0.031 | 0.405 | 0.315 | 0.857 | 0.152 | 0.072 | 0.015 | 0.230 | 0.122 | 0.000 | -0.009 | 0.247 | 0.615 |
| tibetan_classical | 4.437 | 3.668 | 2.838 | 0.858 | 0.720 | 3.180 | 1.781 | 0.127 | 0.188 | 0.235 | 0.750 | 0.682 | 0.275 | 0.078 | 0.298 | 0.401 | 0.001 | -0.001 | 0.064 | 0.374 |
| romani_nt | 4.073 | 3.270 | 2.736 | 0.823 | 0.715 | 4.537 | 2.476 | 0.033 | 0.295 | 0.249 | 0.799 | 0.454 | 0.146 | 0.033 | 0.341 | 0.389 | -0.004 | -0.004 | 0.093 | 0.389 |
| old_east_slavic | 4.780 | 4.057 | 3.518 | 0.863 | 0.800 | 4.418 | 2.675 | 0.057 | 0.172 | 0.176 | 0.987 | 0.096 | 0.032 | 0.014 | 0.074 | 0.022 | -0.012 | -0.008 | 0.358 | 0.737 |
| *scale s_k* | 0.274 | 0.282 | 0.276 | 0.057 | 0.064 | 1.092 | 0.592 | 0.087 | 0.081 | 0.090 | 0.057 | 0.155 | 0.062 | 0.017 | 0.086 | 0.112 | 0.005 | 0.004 | 0.084 | 0.114 |

## Corpora

| corpus | T | tokens available | size used | types (available) | units | mean length | scheme | text | text date | language attested | licence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| old_french |  | 40937 | full | 6934 | 32 | 4.103 | latin | Old French texts, 9th-13th c. (PROFITEROLE) | period | 9th c. | CC BY-NC-SA 3.0 |
| old_english |  | 23673 | 20k only | 4800 | 29 | 4.419 | latin | West Saxon Gospels, Apollonius, Chronicle A, Orosius (ISWOC) | period | 7th c. | CC BY-NC-SA 3.0 (ISWOC treebank) |
| old_norse |  | 55342 | full | 7836 | 50 | 4.211 | latin | Icelandic texts dated 1150-1450 in IcePaHC (normalized spelling) | period | 12th c. | CC BY-SA 4.0 |
| gothic |  | 55336 | full | 8694 | 26 | 5.172 | latin | Wulfila's Bible, 4th c. | period | 4th c. | CC BY-NC-SA 3.0 |
| german_luther |  | 80000+ | full | 5175 | 30 | 4.507 | latin | German Bible (Luther tradition), NT (NT from Matthew 2) | later | 8th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| ocs |  | 80000+ | full | 20273 | 59 | 4.694 | cyrillic_old | Codex Marianus and other OCS, 10th-11th c. | period | 9th c. | CC BY-NC-SA 3.0 |
| old_east_slavic |  | 55484 | full | 17740 | 58 | 4.429 | cyrillic_old | Old East Slavic chronicles and texts, 11th-15th c. (TOROT) | period | 11th c. | CC BY-NC-SA 3.0 |
| czech_kralice |  | 80000+ | full | 9870 | 39 | 4.432 | latin | Czech Bible (Kralice tradition), NT (NT from Matthew 2) | later | 13th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| hungarian_bible |  | 80000+ | full | 12499 | 33 | 5.081 | latin | Hungarian Bible (Karoli tradition), NT (NT from Matthew 2) | later | 12th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| basque_1571 |  | 79411 | full | 10834 | 34 | 6.169 | latin | Leizarraga's New Testament, 1571 (NT from Matthew 2) | later | glosses 10th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| romani_nt | T | 80000+ | full | 5187 | 29 | 4.522 | latin | Romani (Vlax) New Testament, modern (NT from Matthew 2) | later | word lists 16th c.; in Europe by 14th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| hindi_bible | T | 80000+ | full | 4251 | 46 | 4.023 | brahmic_phonemic | Hindi Bible, NT, modern (nearest large Indo-Aryan text to early Romani) (NT from Matthew 2) | later | 12th c. (early Hindi) | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| armenian_classical | T | 72625 | full | 11290 | 36 | 4.693 | letters_bare | Classical Armenian, 5th c. texts (CAVaL) | period | 5th c. | CC BY-SA 4.0 |
| greek_nt | T | 80000+ | full | 11158 | 24 | 4.914 | greek | Greek New Testament (koine; the church text in use in 1400) | period | antiquity | CC BY-NC-SA 3.0 |
| greek_byzantine | T | 24289 | 20k only | 4892 | 26 | 4.902 | greek | Sphrantzes, Chronicle (Byzantine Greek, events 1401-1477) | period | antiquity | CC BY-NC-SA 3.0 (PROIEL treebank) |
| greek_herodotus |  | 80000+ | full | 15998 | 24 | 5.223 | greek | Herodotus, Histories (Ionic, 5th c. BC) | period | antiquity | CC BY-NC-SA 3.0 |
| hebrew_biblical | T | 80000+ | full | 15127 | 32 | 6.309 | hebrew_vocalized | Masoretic Pentateuch portions (PTNK), pointed | period | antiquity | CC BY-SA 4.0 |
| arabic_quran | T | 78248 | full | 17962 | 34 | 7.468 | arabic_vocalized | Qur'an (Tanzil simple text), vocalized | period | 7th c. | Tanzil Quran Text, CC BY 3.0 (verbatim copy, attribution to tanzil.net) |
| syriac_peshitta | T | 65581 | full | 10206 | 22 | 4.113 | arabic_abjad | Peshitta New Testament, unpointed (NT from Matthew 2) | period | 2nd c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| geez | T | 38629 | full | 12395 | 36 | 6.437 | ethiopic_phonemic | Ge'ez Genesis and Psalms | period | 4th c. | repo biniama/ethiopic-bible-data is Apache-2.0; text from ethiopicbible.com (ancient text) |
| persian_shahnameh | T | 80000+ | full | 6736 | 34 | 3.48 | arabic_abjad | Ferdowsi, Shahnameh, c. 1010 (verse), Arabic script without short vowels | period | 9th c. (New Persian) | Ferdowsi, Shahnameh (c. 1010), public-domain text; repo AliNajafi1998/ShahnamehTextGenerating has no licence file |
| turkish_bible | T | 67368 | full | 12876 | 32 | 6.152 | turkish | Turkish Bible, NT, modern (proxy for Ottoman) (NT from Matthew 2) | later | 8th c. (Old Turkic) | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| uyghur_ud | T | 32291 | 20k only | 11921 | 32 | 6.248 | uyghur | Modern Uyghur prose (closest living relative of Chagatai) | later | 8th c. (Old Turkic) | CC BY-SA 4.0 |
| mongolian_wiki | T | 58548 | full | 13091 | 37 | 5.811 | cyrillic_modern | Modern Khalkha Mongolian, encyclopedia articles, Cyrillic | later | 13th c. | CC BY-SA 4.0 (mn.wikipedia.org article text via the MediaWiki API) |
| coptic_sahidic | T | 24006 | 20k only | 9893 | 30 | 6.147 | letters_bare | Sahidic Coptic (Shenoute, Gospels, Apophthegmata), 4th-5th c.; words are bound groups | period | 2nd c. | CC BY 4.0 |
| coptic_bohairic | T | 73196 | full | 13818 | 31 | 5.349 | letters_bare | Bohairic Coptic New Testament (NT from Matthew 2) | period | 2nd c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| old_georgian | T | 27337 | 20k only | 9373 | 38 | 6.519 | letters_bare | Old Georgian hagiography (GLC), 5th-11th c. | period | 5th c. | unknown (probe) |
| chinese_classical |  | 58381 | full | 1917 | 31 | 4.141 | pinyin | Classical Chinese (Analects, Mencius etc.), Mandarin pinyin readings + tone | period | antiquity | CC BY-SA 4.0 |
| sanskrit_vedic |  | 43829 | full | 12579 | 49 | 5.477 | iast_phonemic | Vedic Sanskrit prose and verse | period | antiquity | CC BY-SA 4.0 |
| tibetan_classical |  | 80000+ | full | 3255 | 39 | 3.161 | tibetan | mDzangs blun (Sutra of the Wise and the Foolish), 9th c. translation; word-segmented | period | 7th c. | no licence file in tibetan-nlp/classical-tibetan-corpus; used for statistics only, not redistributed |
| akkadian |  | 20134 | 20k only | 3063 | 31 | 5.309 | latin | Assyrian royal inscriptions, normalized transcription | period | antiquity | CC BY-SA 4.0 |
| korean_bible |  | 63181 | full | 13998 | 63 | 5.949 | hangul_jamo | Korean Bible, modern; jamo (NT from Matthew 2) | later | idu/hyangchal before 1438; Hangul 1443 | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| kannada_bible |  | 68969 | full | 18080 | 48 | 7.799 | brahmic_phonemic | Kannada Bible, NT, modern (NT from Matthew 2) | later | 5th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| vietnamese_bible |  | 80000+ | full | 2111 | 39 | 4.072 | vietnamese | Vietnamese Bible, NT, modern Latin script (period script was Chu Nom) (NT from Matthew 2) | later | 13th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| malay_indonesian |  | 80000+ | full | 5014 | 25 | 5.839 | latin | Indonesian Bible, NT, modern (proxy for Old Malay) (NT from Matthew 2) | later | 7th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| nahuatl_nt |  | 80000+ | full | 8203 | 31 | 6.707 | latin | Nahuatl New Testament, modern (NT from Matthew 2) | later | alphabetic writing only after 1521 | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| kabyle_nt |  | 80000+ | full | 10563 | 34 | 4.763 | latin | Kabyle (Berber) New Testament, modern (NT from Matthew 2) | later | medieval Berber in Arabic script, 12th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| arabic_quran__abjad | T | 78248 | full | 14746 | 31 | 4.254 | arabic_abjad | Qur'an (Tanzil simple text), vocalized [consonant text, short vowels unwritten] | period | 7th c. | Tanzil Quran Text, CC BY 3.0 (verbatim copy, attribution to tanzil.net) |
| hebrew_biblical__abjad | T | 80000+ | full | 12830 | 22 | 3.812 | hebrew_abjad | Masoretic Pentateuch portions (PTNK), pointed [unpointed consonant text] | period | antiquity | CC BY-SA 4.0 |
| geez__fidel | T | 38629 | full | 12395 | 189 | 3.967 | ethiopic_syllabic | Ge'ez Genesis and Psalms [one unit per fidel syllable sign] | period | 4th c. | repo biniama/ethiopic-bible-data is Apache-2.0; text from ethiopicbible.com (ancient text) |
| sanskrit_vedic__akshara |  | 43829 | full | 12579 | 1821 | 2.688 | iast_syllabic | Vedic Sanskrit prose and verse [one unit per akshara] | period | antiquity | CC BY-SA 4.0 |
| chinese_classical__hanzi |  | 58388 | full | 4025 | 3200 | 1.05 | hanzi | Classical Chinese (Analects, Mencius etc.), Mandarin pinyin readings + tone [one unit per character] | period | antiquity | CC BY-SA 4.0 |
| korean_bible__syllable |  | 63181 | full | 13998 | 896 | 2.873 | hangul_syllabic | Korean Bible, modern; jamo [one unit per syllable block] (NT from Matthew 2) | later | idu/hyangchal before 1438; Hangul 1443 | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| tibetan_classical__syllable_words |  | 133875 | full | 1907 | 40 | 2.512 | tibetan_syllables | mDzangs blun (Sutra of the Wise and the Foolish), 9th c. translation; word-segmented [every syllable its own word] | period | 7th c. | no licence file in tibetan-nlp/classical-tibetan-corpus; used for statistics only, not redistributed |
| greek_nt__digraph | T | 80000+ | full | 11158 | 25 | 5.078 | greek_digraph | Greek New Testament (koine; the church text in use in 1400) [theta phi chi psi xi as two units] | period | antiquity | CC BY-NC-SA 3.0 |
| hungarian_bible__folded |  | 80000+ | full | 12167 | 24 | 5.081 | letters_bare | Hungarian Bible (Karoli tradition), NT [diacritics stripped] (NT from Matthew 2) | later | 12th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| czech_kralice__folded |  | 80000+ | full | 9617 | 24 | 4.432 | letters_bare | Czech Bible (Kralice tradition), NT [diacritics stripped] (NT from Matthew 2) | later | 13th c. | CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015) |
| latin_bede |  | 34873 | full | 10627 | 24 | 6.085 | lib10 (a-z, accents folded) | Bede, Historia ecclesiastica (8th c.) | period | antiquity / 10th c. | see REPORT10_FOUNDATION.md |
| latin_caesar |  | 34873 | full | 8305 | 22 | 6.105 | lib10 (a-z, accents folded) | Caesar, De bello Gallico | period | antiquity / 10th c. | see REPORT10_FOUNDATION.md |
| italian_dante |  | 34873 | full | 6494 | 22 | 3.924 | lib10 (a-z, accents folded) | Dante, Inferno (verse, c. 1320) | period | antiquity / 10th c. | see REPORT10_FOUNDATION.md |
| italian_prose |  | 34873 | full | 5322 | 22 | 4.585 | lib10 (a-z, accents folded) | Boccaccio, Decameron (c. 1350) | period | antiquity / 10th c. | see REPORT10_FOUNDATION.md |
