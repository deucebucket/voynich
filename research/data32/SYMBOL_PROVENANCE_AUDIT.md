# Symbol Lab provenance audit (round 101, part A)

## Verified first: pXXXI_04

`cappelli_abbrev_signs:pXXXI_04` (two hooked e-shaped letters side by side). Read from Cappelli, *Lexicon abbreviaturarum* (Leipzig 1901), Internet Archive `lexiconabbreviat00capp`, page image n36 = printed p. XXXI (https://archive.org/details/lexiconabbreviat00capp/page/n36).

- **What Cappelli prints:** the sign `e e` with a small hooked stroke above each e, glossed **"= esse. - Z. B.:"**; the example on the next line is `d` + the same `e e` with the strokes, and a stroke over the final `t`, **= deessent**.
- **Where:** p. XXXI, single list (sign left, reading right), 5th entry, after the d-entries (decernimus, derelicto, creditur) and before the f-entries (feriis, frequenter, fervet, firmum).
- **Section of the introduction:** the 'third sign' (p. XXIX: *Das dritte Zeichen ist nichts andres als eine schraege Linie ...*). At p. XXX Cappelli turns to *ein Zeichen, das die Anfangs- oder mittleren Buchstaben der Woerter schneidet oder ueber ihnen steht* and gives *eine alphabetische Liste derselben* (pp. XXX-XXXI): b..., c..., d..., **e = esse**, f..., g....
- **So the small strokes ABOVE the e's are the abbreviation sign itself.** Our first trace had only the two e's: the crop box (y 980-1027 on the page image) cut the strokes off, and the coarse polygon flattened the e's. Image of the fault: `data101/verification/cappelli_pXXXI_04_check.png` (top: old trace; middle: old crop; bottom: the printed sign).
- **Re-traced (2026-11-22):** `scripts101/1002_cappelli_retrace.py` re-cut it from the page image with both hooked strokes (new file `data101/cappelli_retrace/svg/pXXXI_04.svg`, bounding box x 141-223, y 930-1022 on page image n36), together with the other seven Cappelli signs that had lost their superscript mark (pXXVI_15, pXXVII_01, pXXVII_03, pXXXIII_07, pXXXV_06, pXXXV_08, pXXXV_09). Checked on `data101/cappelli_retrace/sheet.png` (page | old trace | new trace); now verified.
- The old meaning tag (`OCR gloss: €SS6.2— "1D.`) was OCR garbage; replaced by the printed reading.


Built by `scripts101/1001_provenance.py` (do not edit by hand). Issues #183, #181.

Standard: every Symbol Lab sign needs documented research behind it. Every sign must carry a specific citation and stable URL, a date only where a source gives one (with basis and confidence; pre1450 yes/no/unknown), the licence of the image, how it was produced, whether it was checked against its source image, and a meaning only where a cited source states it.

Field contract: `data101/provenance/SCHEMA.md`. Records: inline in `data32/symbollab_sets.json` and `data31/merchant_marks/symbollab_set.json`, and in `data101/provenance/provenance_index.json`.

## How items are classed

- **compliant**: all fields present, image verified against its source (or a font rendering), no open flag.
- **fixed**: compliant after a correction in this audit (relabelled, year corrected from Hudd's printed text, unsourced meaning removed).
- **flagged**: still short of the standard; the flags say why. Flagged items stay in the Lab with an `unverified` badge and are hidden by the `verified only` filter when `verified` is false.

pre1450 rule: `yes` if the dated range lies wholly before 1450, or is a documented use span starting before 1450 with high/medium confidence; `no` if it starts in or after 1450; otherwise `unknown`. A font rendering counts as verified (it is the font's outline) but carries `modern_font_form` when the font is a modern design of a historic sign: it says nothing about the period shape.

## Per set

| Set | Items | Dated | pre1450 yes / no / unknown | Verified | Compliant | Fixed | Flagged |
|---|---|---|---|---|---|---|---|
| alchemical | 116 | 116 | 0 / 0 / 116 | 116 | 116 | 0 | 0 |
| planetary_zodiac | 22 | 21 | 0 / 0 / 22 | 21 | 0 | 0 | 22 |
| apothecary | 5 | 0 | 0 / 0 / 5 | 5 | 0 | 0 | 5 |
| scribal_abbreviation | 12 | 12 | 0 / 0 / 12 | 12 | 0 | 0 | 12 |
| tironian | 1 | 1 | 0 / 0 / 1 | 1 | 1 | 0 | 0 |
| cistercian | 36 | 36 | 0 / 0 / 36 | 0 | 0 | 0 | 36 |
| runes | 103 | 103 | 88 / 0 / 15 | 103 | 103 | 0 | 0 |
| masons_marks | 1136 | 1136 | 168 / 62 / 906 | 1072 | 1071 | 1 | 64 |
| masons_grids | 14 | 14 | 0 / 14 / 0 | 0 | 0 | 0 | 14 |
| gothic_textura_fonts | 158 | 53 | 0 / 53 / 105 | 158 | 158 | 0 | 0 |
| gothic_fraktur_fonts | 157 | 0 | 0 / 157 / 0 | 157 | 157 | 0 | 0 |
| cappelli_abbrev_signs | 52 | 52 | 0 / 0 / 52 | 52 | 22 | 30 | 0 |
| neumes_square_greciliae | 90 | 90 | 0 / 0 / 90 | 90 | 90 | 0 | 0 |
| neumes_adiastematic | 294 | 294 | 294 / 0 / 0 | 294 | 294 | 0 | 0 |
| freemasonic_later | 27 | 0 | 0 / 27 / 0 | 0 | 0 | 0 | 27 |
| voynich_drawn_objects | 1058 | 1058 | 1058 / 0 / 0 | 721 | 721 | 0 | 337 |
| apothecary_handwritten | 16 | 16 | 4 / 3 / 9 | 16 | 16 | 0 | 0 |
| alchemical_unicode | 123 | 123 | 0 / 0 / 123 | 123 | 116 | 0 | 7 |
| alchemical_dated_pre1450 | 89 | 89 | 89 / 0 / 0 | 89 | 89 | 0 | 0 |
| alchemical_dated_later | 24 | 24 | 0 / 24 / 0 | 24 | 24 | 0 | 0 |
| bristol_merchant_marks_hudd1911 | 488 | 436 | 228 / 208 / 52 | 476 | 186 | 107 | 195 |
| **total** | 4021 | 3674 | 1929 / 548 / 1544 | 3530 | 3164 | 138 | 719 |

Voynich glyph sets posted from `results30/` (no set file) get set-level records (`set_defaults` in the provenance index): `voynich-glyphs`, `voynich-parts`, `voynich-glyphs-v1`, `voynich-parts-v1`, `voynich-glyphs-v3`, `voynich-glyphs-v3-hand1`, `voynich-glyphs-v3-hand2`, `voynich-glyphs-v3-hand3`, `voynich-glyphs-v3-hand4`, `voynich-glyphs-v3-hand5`: date 1404-1438 (vellum radiocarbon, medium), produced = traced by agent, verified = false (no per-glyph check against the folio in this audit).

## Specific findings

- **Hudd (Bristol merchants' marks):** owner names and inscriptions in the index are regex extractions from Google Books OCR. Visual check of 288 entries against the scan was used (data101/verification/hudd_verify.json); names and years were taken from the printed text where checked. Years not proofread but confirmed by the Abbots Leigh transcription (nos. 34-123) are high confidence; other OCR years are medium and flagged.
- **Rziha masons' marks:** the plates print style headings only (Romanisch, Gothisch, ...); the year ranges are a flagged convention (confidence low), so most Gothic marks are pre1450 `unknown`. Romanesque and Roman marks fall wholly before 1450 and are `yes` on that convention. Plate-by-plate visual checks: data101/verification/rziha_verify.json.
- **Hudd, checked against the scan (data101/verification/hudd_verify.json):** all 488 traces viewed beside their plate crops (476 ok; 12 defective: 21 and 22 miss the star / box-and-cross above the mark, and the plate ring was not removed on 81, 169-172, 219, 259, 445, 467, 468, 478, 483). Hudd's printed entry read for 288 marks (including every mark the index dated before 1450): 103 index owners were wrong or missing and 35 index years wrong. Examples: 51 is Gilbert le Proute, not Roger; 57's seal date is 1346 (1373 is a later use); 131-133, 136 and 141 are 1392; 410-424 are bale marks of 1751 (the index had Roger Palmer, 1253); 55, 67, 70, 118 and 458 carry mayoralty, will or biographical years, not seal dates, so their date is removed. Names now come from the printed entry ('Hudd N: owner'); marks 234-405, 432-438 and 463-483 (all 1450 or later) were not proofread and stay flagged.
- **Rziha, checked against the plates (data101/verification/rziha_verify.json):** all 66 plates and all 1,136 traces viewed: 1,072 ok, 64 defective (split or merged marks, shield outlines instead of the mark on plates 1, 6, 11, 28, 37, 45, lost dotted arcs, plate 65 Byzantine fragments). Some printed marks were never extracted (e.g. Nr 100, 198, 530, 712, 978, dotted marks on plate 58). Rziha prints only five years, all in building sub-headings: 1473 (Altmuenster portal) and 1498 (Aussee) and 1561 (Hofgastein) on plate 9, 1396 (Gruft des St. Adalbert, Prague) on plate 13, 1470 (Kaefermarkt) on plate 23; marks in those groups (matched by their OCR'd printed Nr, duplicates skipped) now carry that year (medium). Plate 57 Nr 977 is Romanesque (Gelnhausen), not Renaissance.
- **Planetary/zodiac:** the shapes are modern Noto forms; period forms are not documented in this set (flag `period_form_not_documented`). Traced 15th-c. forms belong in the period set `astro_planetary_forms_15c`.
- **Jupiter 4-form:** relabelled 'Jupiter, 4-like form (builder's schematic, not a facsimile)', date removed, meaning removed; it was drawn from a verbal description, not from a manuscript.
- **Alchemical (Unicode):** dated by the source tables of the Unicode repertoire, 1620-1720 (Newman et al. 2009, N3584, p. 2); pre1450 `unknown` because individual signs may be older and were not checked.
- **Gothic fonts:** modern typefaces; no period date except UnifrakturMaguntia (modelled on the Gutenberg B42 type, 1454-55, pre1450 `no`). Fraktur is a post-1450 tradition (`no`).
- **Cappelli signs:** 1901 drawings; meaning glosses are OCR, flagged until proofread.
- **Secondary dating:** cistercian, runes, tironian, scribal abbreviations and square neumes are dated from Wikipedia (secondary), confidence low and flagged `date_secondary_source`; this is honest but not 'heavy research'. Primary-source dating is the open work.

## Flagged items by set

### alchemical: Alchemical symbols (Unicode block U+1F700-1F773)

Flags: `earlier_use_not_checked` 116, `modern_font_form` 116


### planetary_zodiac: Planetary, lunar-node and zodiac signs

Flags: `date_secondary_source` 21, `modern_font_form` 21, `period_form_not_documented` 21, `meaning_removed_unsourced` 1, `relabelled` 1, `schematic_not_facsimile` 1

- period_form_not_documented (21): `planetary_zodiac.u2609`, `planetary_zodiac.u263D`, `planetary_zodiac.u263F`, `planetary_zodiac.u2640`, `planetary_zodiac.u2642`, `planetary_zodiac.u2643`, `planetary_zodiac.u2644`, `planetary_zodiac.u260A`, `planetary_zodiac.u260B`, `planetary_zodiac.u2648`, `planetary_zodiac.u2649`, `planetary_zodiac.u264A`, `planetary_zodiac.u264B`, `planetary_zodiac.u264C`, `planetary_zodiac.u264D`, `planetary_zodiac.u264E`, `planetary_zodiac.u264F`, `planetary_zodiac.u2650`, `planetary_zodiac.u2651`, `planetary_zodiac.u2652`, `planetary_zodiac.u2653`
- schematic_not_facsimile (1): `planetary_zodiac.jupiter_4form`

### apothecary: Apothecary weight and recipe signs

Flags: `date_unsourced` 5, `meaning_secondary_source` 5, `meaning_unverifiable` 5, `modern_font_form` 5

- date_unsourced, meaning_unverifiable (5): `apothecary.u211E`, `apothecary.u2125`, `apothecary.u292`, `apothecary.u2108`, `apothecary.u2114`

### scribal_abbreviation: Latin scribal abbreviation marks (precomposed Unicode medieval letters)

Flags: `date_range_builder_summary` 12, `meaning_secondary_source` 12, `modern_font_form` 12

- date_range_builder_summary (12): `scribal_abbreviation.uA751`, `scribal_abbreviation.uA753`, `scribal_abbreviation.uA757`, `scribal_abbreviation.uA759`, `scribal_abbreviation.uA76F`, `scribal_abbreviation.uA770`, `scribal_abbreviation.uA76B`, `scribal_abbreviation.uA76D`, `scribal_abbreviation.uA75D`, `scribal_abbreviation.uA75B`, `scribal_abbreviation.uA765`, `scribal_abbreviation.u204A`

### tironian: Tironian notes (Roman shorthand)

Flags: `date_secondary_source` 1, `modern_font_form` 1


### cistercian: Cistercian numerals (units, tens, hundreds, thousands primitives)

Flags: `date_secondary_source` 36, `not_a_facsimile` 36

- not verified (36): `cistercian.1`, `cistercian.2`, `cistercian.3`, `cistercian.4`, `cistercian.5`, `cistercian.6`, `cistercian.7`, `cistercian.8`, `cistercian.9`, `cistercian.10`, `cistercian.20`, `cistercian.30`, `cistercian.40`, `cistercian.50`, `cistercian.60`, `cistercian.70`, `cistercian.80`, `cistercian.90`, `cistercian.100`, `cistercian.200`, `cistercian.300`, `cistercian.400`, `cistercian.500`, `cistercian.600`, `cistercian.700`, `cistercian.800`, `cistercian.900`, `cistercian.1000`, `cistercian.2000`, `cistercian.3000`, `cistercian.4000`, `cistercian.5000`, `cistercian.6000`, `cistercian.7000`, `cistercian.8000`, `cistercian.9000`

### runes: Runes: Elder Futhark, Younger Futhark, Anglo-Saxon futhorc, medieval runes

Flags: `date_secondary_source` 103, `modern_font_form` 103, `latin_letter_equivalent` 2


### masons_marks: Masons' marks (Steinmetzzeichen), Rziha 1881/1883 plates

Flags: `style_period_convention` 1120, `printed_number_ocr` 847, `trace_defect` 64, `printed_number_ocr_duplicate` 54, `building_date_from_heading` 16, `style_corrected_from_plate_heading` 1

- trace_defect (64): `rziha.t01.06`, `rziha.t01.07`, `rziha.t01.08`, `rziha.t05.09`, `rziha.t05.11`, `rziha.t05.12`, `rziha.t06.04`, `rziha.t07.02`, `rziha.t07.04`, `rziha.t11.06`, `rziha.t11.07`, `rziha.t13.01`, `rziha.t13.02`, `rziha.t16.01`, `rziha.t16.09`, `rziha.t16.10`, `rziha.t25.17`, `rziha.t25.20`, `rziha.t26.04`, `rziha.t28.01`, `rziha.t29.04`, `rziha.t29.09`, `rziha.t33.10`, `rziha.t33.15`, `rziha.t33.18`, `rziha.t33.19`, `rziha.t33.20`, `rziha.t33.21`, `rziha.t36.03`, `rziha.t36.07`, `rziha.t37.05`, `rziha.t44.06`, `rziha.t45.10`, `rziha.t45.12`, `rziha.t45.13`, `rziha.t45.14`, `rziha.t51.10`, `rziha.t51.12`, `rziha.t57.11`, `rziha.t57.13`, `rziha.t57.14`, `rziha.t58.05`, `rziha.t58.14`, `rziha.t58.15`, `rziha.t59.13`, `rziha.t60.08`, `rziha.t60.10`, `rziha.t60.13`, `rziha.t60.15`, `rziha.t61.15`, `rziha.t61.16`, `rziha.t61.17`, `rziha.t61.18`, `rziha.t65.01`, `rziha.t65.02`, `rziha.t65.03`, `rziha.t65.04`, `rziha.t65.05`, `rziha.t66.17`, `rziha.t66.18` ...

### masons_grids: Masons' lodge grids (Rziha's 14 General-Schluessel)

Flags: `nineteenth_century_reconstruction` 14

- not verified (14): `rziha.schluessel.I`, `rziha.schluessel.Ia`, `rziha.schluessel.Ib`, `rziha.schluessel.Ic`, `rziha.schluessel.II`, `rziha.schluessel.IIa`, `rziha.schluessel.IIb`, `rziha.schluessel.IIc`, `rziha.schluessel.III`, `rziha.schluessel.IIIa`, `rziha.schluessel.IIIb`, `rziha.schluessel.IIIc`, `rziha.schluessel.IV`, `rziha.schluessel.IVa`

### gothic_textura_fonts: Gothic textura-style typefaces, Latin letters

Flags: `modern_font_form` 158, `modern_typeface_not_period_letterform` 158


### gothic_fraktur_fonts: Gothic Fraktur/blackletter typefaces, Latin letters

Flags: `modern_font_form` 157, `modern_typeface_not_period_letterform` 157, `tradition_post1450` 157


### cappelli_abbrev_signs: Cappelli abbreviation signs (hand-drawn, Lexicon abbreviaturarum 1901)

Flags: `date_scope_only` 52, `drawing_1901_after_medieval_forms` 52, `meaning_proofread` 52, `meaning_corrected_from_scan` 27, `retraced_superscript_restored` 8


### neumes_square_greciliae: Square-notation neume shapes (Greciliae font)

Flags: `date_secondary_source` 90, `modern_font_form` 90


### neumes_adiastematic: Adiastematic neumes (St Gall, Einsiedeln, Laon; Gregorio fonts)

Flags: `font_drawn_after_manuscript` 294


### freemasonic_later: Freemasonic and pigpen signs (LATER: 17th-18th c.)

Flags: `date_secondary_source` 27, `later_set` 27

- not verified (27): `freemasonic_later.pigpen_A`, `freemasonic_later.pigpen_B`, `freemasonic_later.pigpen_C`, `freemasonic_later.pigpen_D`, `freemasonic_later.pigpen_E`, `freemasonic_later.pigpen_F`, `freemasonic_later.pigpen_G`, `freemasonic_later.pigpen_H`, `freemasonic_later.pigpen_I`, `freemasonic_later.pigpen_J`, `freemasonic_later.pigpen_K`, `freemasonic_later.pigpen_L`, `freemasonic_later.pigpen_M`, `freemasonic_later.pigpen_N`, `freemasonic_later.pigpen_O`, `freemasonic_later.pigpen_P`, `freemasonic_later.pigpen_Q`, `freemasonic_later.pigpen_R`, `freemasonic_later.pigpen_S`, `freemasonic_later.pigpen_T`, `freemasonic_later.pigpen_U`, `freemasonic_later.pigpen_V`, `freemasonic_later.pigpen_W`, `freemasonic_later.pigpen_X`, `freemasonic_later.pigpen_Y`, `freemasonic_later.pigpen_Z`, `freemasonic_later.square_compasses`

### voynich_drawn_objects: Voynich drawn objects (round 56)

Flags: `vellum_date_not_ink_date` 1058, `trace_unverified` 337

- trace_unverified (337): `voynich_drawn_objects.f75r_06`, `voynich_drawn_objects.f75v_02`, `voynich_drawn_objects.f75v_07`, `voynich_drawn_objects.f75v_08`, `voynich_drawn_objects.f75v_09`, `voynich_drawn_objects.f75v_10`, `voynich_drawn_objects.f75v_11`, `voynich_drawn_objects.f75v_12`, `voynich_drawn_objects.f75v_13`, `voynich_drawn_objects.f75v_14`, `voynich_drawn_objects.f75v_15`, `voynich_drawn_objects.f75v_16`, `voynich_drawn_objects.f75v_17`, `voynich_drawn_objects.f75v_18`, `voynich_drawn_objects.f75v_19`, `voynich_drawn_objects.f75v_20`, `voynich_drawn_objects.f75v_21`, `voynich_drawn_objects.f75v_22`, `voynich_drawn_objects.f75v_23`, `voynich_drawn_objects.f75v_24`, `voynich_drawn_objects.f75v_25`, `voynich_drawn_objects.f75v_28`, `voynich_drawn_objects.f76v_03`, `voynich_drawn_objects.f76v_05`, `voynich_drawn_objects.f76v_06`, `voynich_drawn_objects.f76v_07`, `voynich_drawn_objects.f76v_09`, `voynich_drawn_objects.f76v_11`, `voynich_drawn_objects.f77r_02`, `voynich_drawn_objects.f77r_03`, `voynich_drawn_objects.f77r_05`, `voynich_drawn_objects.f77r_06`, `voynich_drawn_objects.f77r_08`, `voynich_drawn_objects.f77r_09`, `voynich_drawn_objects.f77r_11`, `voynich_drawn_objects.f77r_16`, `voynich_drawn_objects.f77r_19`, `voynich_drawn_objects.f77v_01`, `voynich_drawn_objects.f77v_02`, `voynich_drawn_objects.f77v_04`, `voynich_drawn_objects.f77v_06`, `voynich_drawn_objects.f77v_07`, `voynich_drawn_objects.f77v_08`, `voynich_drawn_objects.f77v_09`, `voynich_drawn_objects.f77v_10`, `voynich_drawn_objects.f77v_11`, `voynich_drawn_objects.f77v_12`, `voynich_drawn_objects.f77v_14`, `voynich_drawn_objects.f77v_15`, `voynich_drawn_objects.f77v_19`, `voynich_drawn_objects.f77v_21`, `voynich_drawn_objects.f77v_22`, `voynich_drawn_objects.f77v_25`, `voynich_drawn_objects.f78r_01`, `voynich_drawn_objects.f78r_03`, `voynich_drawn_objects.f78r_04`, `voynich_drawn_objects.f78r_05`, `voynich_drawn_objects.f78r_06`, `voynich_drawn_objects.f78r_07`, `voynich_drawn_objects.f78r_09` ...

### apothecary_handwritten: Apothecary signs (handwritten)

Flags: `century_fraction_convention` 9, `drawing_1901_after_medieval_forms` 7


### alchemical_unicode: Alchemical signs (Unicode)

Flags: `modern_font_form` 123, `earlier_use_not_checked` 116, `date_secondary_source` 7, `period_form_not_documented` 7

- period_form_not_documented (7): `alchemical_unicode.u2609`, `alchemical_unicode.u263D`, `alchemical_unicode.u263F`, `alchemical_unicode.u2640`, `alchemical_unicode.u2642`, `alchemical_unicode.u2643`, `alchemical_unicode.u2644`

### alchemical_dated_pre1450: Alchemical signs (dated, pre-1450)

Flags: `facsimile_1887_not_manuscript` 89, `apparatus_drawing` 7


### alchemical_dated_later: Alchemical signs (dated, later)

Flags: `facsimile_1887_not_manuscript` 24, `apparatus_drawing` 3


### bristol_merchant_marks_hudd1911: Bristol merchants' marks (A. E. Hudd, 1911; seals 13th c.-1653)

Flags: `year_from_ocr_regex_unchecked` 172, `name_from_ocr_unchecked` 121, `owner_corrected_from_text` 103, `year_corrected_from_text` 31, `trace_defect` 12, `year_removed_not_in_entry` 6

- name_from_ocr_unchecked, year_from_ocr_regex_unchecked (105): `hudd.236`, `hudd.243`, `hudd.244`, `hudd.245`, `hudd.246`, `hudd.251`, `hudd.252`, `hudd.253`, `hudd.255`, `hudd.256`, `hudd.258`, `hudd.262`, `hudd.263`, `hudd.264`, `hudd.265`, `hudd.267`, `hudd.269`, `hudd.273`, `hudd.274`, `hudd.275`, `hudd.276`, `hudd.277`, `hudd.278`, `hudd.280`, `hudd.283`, `hudd.284`, `hudd.290`, `hudd.292`, `hudd.293`, `hudd.294`, `hudd.295`, `hudd.298`, `hudd.299`, `hudd.300`, `hudd.302`, `hudd.303`, `hudd.304`, `hudd.308`, `hudd.310`, `hudd.311`, `hudd.313`, `hudd.314`, `hudd.315`, `hudd.317`, `hudd.321`, `hudd.322`, `hudd.324`, `hudd.325`, `hudd.326`, `hudd.327`, `hudd.328`, `hudd.329`, `hudd.332`, `hudd.333`, `hudd.338`, `hudd.339`, `hudd.340`, `hudd.342`, `hudd.343`, `hudd.344` ...
- year_from_ocr_regex_unchecked (63): `hudd.237`, `hudd.238`, `hudd.239`, `hudd.241`, `hudd.242`, `hudd.247`, `hudd.248`, `hudd.249`, `hudd.257`, `hudd.260`, `hudd.261`, `hudd.266`, `hudd.268`, `hudd.270`, `hudd.271`, `hudd.272`, `hudd.279`, `hudd.281`, `hudd.282`, `hudd.285`, `hudd.286`, `hudd.289`, `hudd.291`, `hudd.301`, `hudd.305`, `hudd.306`, `hudd.309`, `hudd.316`, `hudd.318`, `hudd.319`, `hudd.323`, `hudd.330`, `hudd.331`, `hudd.334`, `hudd.335`, `hudd.345`, `hudd.348`, `hudd.351`, `hudd.352`, `hudd.357`, `hudd.363`, `hudd.364`, `hudd.366`, `hudd.367`, `hudd.370`, `hudd.371`, `hudd.372`, `hudd.381`, `hudd.382`, `hudd.383`, `hudd.387`, `hudd.393`, `hudd.394`, `hudd.403`, `hudd.463`, `hudd.465`, `hudd.467`, `hudd.469`, `hudd.473`, `hudd.475` ...
- name_from_ocr_unchecked (15): `hudd.235`, `hudd.254`, `hudd.287`, `hudd.296`, `hudd.297`, `hudd.312`, `hudd.336`, `hudd.337`, `hudd.341`, `hudd.350`, `hudd.365`, `hudd.377`, `hudd.379`, `hudd.401`, `hudd.402`
- trace_defect (8): `hudd.21`, `hudd.22`, `hudd.81`, `hudd.169`, `hudd.170`, `hudd.171`, `hudd.172`, `hudd.219`
- trace_defect, year_from_ocr_regex_unchecked (3): `hudd.259`, `hudd.468`, `hudd.478`
- name_from_ocr_unchecked, trace_defect, year_from_ocr_regex_unchecked (1): `hudd.483`
