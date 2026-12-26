# data32: symbology reference library (issue #183, part 1)

**Data only.** No Voynich matching, no meaning substitution. Built by `scripts32/320_build_symbology.py` (fonts are fetched to `data32/_fonts_cache/`, not committed; PNGs need ImageMagick with librsvg).

Layout: `data32/<system>/svg/<id>.svg` (1000x1000 em box, black on transparent, glyph fitted to 800x800 and centred), `png/<id>.png` (128x128, transparent), `index.json` (per-sign records); `data32/index.json` (all systems + skipped list); `data32/symbollab_sets.json` (`[{set_id, name, items:[{id,name,svg_path,meaning,date,source}]}]` for the dashboard Symbol Lab; `svg_path` is relative to `data32/`).

Per-sign fields: name, meaning, date (`text`, `start`, `end`), `pre1450` (`yes` / `likely` / `partly` / `unverified`; **`unverified` means not shown to be pre-1450, not that it is later**), region, sources (URLs), licence, glyph_source, note.

## Systems and counts

| System | Signs | pre1450: yes / likely / partly / unverified | Glyph source |
|---|---|---|---|
| alchemical (Unicode 1F700-1F773) | 116 | 0 / 0 / 0 / 116 | Noto Sans Symbols |
| planetary_zodiac (7 planets, 2 lunar nodes, 12 zodiac, Jupiter 4-form) | 22 | 7 / 15 / 0 / 0 | Noto Sans Symbols; one schematic drawing |
| apothecary (℞ ℥ ʒ ℈ ℔) | 5 | 0 / 0 / 0 / 5 | Junicode |
| scribal_abbreviation (ꝑ ꝓ ꝗ ꝙ ꝯ ꝰ ꝫ ꝭ ꝝ ꝛ ꝥ ⁊) | 12 | 12 / 0 / 0 / 0 | Junicode |
| tironian (et only) | 1 | 1 / 0 / 0 / 0 | Junicode |
| cistercian (1-9, 10-90, 100-900, 1000-9000) | 36 | 36 / 0 / 0 / 0 | drawn from published geometry (as data27) |
| runes (Elder 24, Younger 25 incl. short-twig, futhorc 34, Franks Casket 5, medieval 15) | 103 | 88 / 0 / 15 / 0 | Noto Sans Runic |

Total 295 signs: 144 `yes`, 15 `likely`, 15 `partly`, 121 `unverified`. Treat `likely` and `partly` as leads.

## Licences

Glyph outlines are renderings of Unicode characters from SIL OFL 1.1 fonts: Noto Sans Symbols, Noto Sans Runic (notofonts.github.io) and Junicode 2.100 (github.com/psb1558/Junicode-font). OFL permits use and redistribution of outputs; per-sign `licence` names the font. Cistercian signs and the Jupiter 4-form are drawn by the builder (CC0). The sign *designs* are ancient or medieval (public domain); only the font outlines carry the OFL attribution.

## Date caveats (read before using any `pre1450` flag)

- **alchemical:** the Unicode block is a compilation from Greek, Arabic and Latin sources spanning about the 3rd to 18th c. This build did not check any sign's first attestation, so all 116 are `unverified`. Meanings are the Unicode character names, not sourced readings.
- **planetary_zodiac:** shapes are the *modern* Noto forms. Planet signs are in Byzantine codices by about the 10th c. (Maunder 1934 via Wikipedia; not read in full). Medieval Jupiter is often 4-like (the Noto Jupiter is already 4-like; `jupiter_4form` is an extra schematic redraw, not a facsimile). Medieval Saturn and Mars shapes that differ from modern were NOT added. Zodiac signs are `likely`, not per-form dated.
- **apothecary:** the weight system is medieval but the printed signs are mostly attested in later print; first manuscript attestation was not verified (Cappelli's Lexicon has a section of signs for coins, measures and weights that should settle it).
- **scribal_abbreviation:** sign classes are medieval (Cappelli, *Lexicon abbreviaturarum*, 1899, 2nd ed. 1912, public domain, https://archive.org/details/lexiconabbreviat00capp, title confirmed). Meanings follow Unicode/Wikipedia/MUFI usage and common palaeographic practice; **Cappelli's plates were not read or vectorised here**, and some meanings (ꝗ in particular) vary by scribe. Combining marks (macron, superscripts) skipped. The capitulum mark is not in the font and was dropped.
- **cistercian / runes:** date ranges from Wikipedia (secondary); Page (2006) and Barnes (2012) are not read. Rune glyphs are standardised Unicode shapes, real inscriptions vary. Medieval runes: dotted/extra letters and golden-number symbols, per-sign dates unchecked; Q and X are Latin-letter equivalents.

## Skipped (and why)

- **masons' marks:** now added, see `data32/masons_marks/README.md` (Rziha 1881/1883 plates; 1136 marks, 14 lodge grids; issues #188/#183).
- **charaktêres (Picatrix, Solomonic seals, ring signs):** no Unicode encoding, manuscript images only. Mathers' 1888 plates are whole pentacles from 16th-17th c. manuscripts; Agrippa 1533 is post-1450. Not vectorised.
- **cipher alphabets / nomenclators:** Meister (1902) plates need hand vectorising. Pre-1450 targets: Gabriele de Lavinde (1379), Simeone de Crema (1401).
- **Tironian notes beyond et:** images only.
- **merchants' marks:** issue #181. **Other numeral systems:** remain in `data27/` (PNG).

Next step for these gaps: obtain scans with a stated licence, trace by hand or with potrace, and add them as new systems with `glyph_source: traced from <scan>`.
