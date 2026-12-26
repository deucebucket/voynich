# data27: number-writing systems attested before about 1440

Reference catalogue for round 27 (issue #170). **Descriptive data, no claims about the Voynich text.** Built by `scripts27/270_numeral_systems.py` from the hand-written records in `scripts27/numeral_data27.py`.

| File | Content |
|---|---|
| `numeral_systems.json` | `meta` + `systems[]`: id, name, family, region, dates (as cited), structure, `how_1_30` (text), `unicode`, `contact15c` (plausibility of a 15th-c. Latin-Europe scribe seeing it; not a finding), `contact_note`, `voynich_echo_note` (visual or structural echo, not evidence), `caveat`, `sources`, `sources_unreachable_at_build`, glyph fields |
| `glyphs/<system>/<label>.png` | one PNG per primitive sign (label = the value it stands for; prefixes like `ta`, `si`, `u`, `t`, `f` mark sub-series) |
| `glyphs/index.json` | per PNG: font, code points, licence, note |
| `url_check.json` | HTTP status of every cited URL at build time |
| `fonts/` | NOT committed. Noto ancient-script fonts (SIL OFL 1.1) that the builder downloads from notofonts.github.io; rebuild with the script |

**Counts:** 58 systems; 45 with at least one glyph file (see `meta`).

**Licences of glyph PNGs.** Unicode-based glyphs are renderings of Unicode characters from SIL OFL 1.1 fonts (Noto, Liberation, STIX Two, Padauk, Jomolhari) or the Apache-2.0 Droid fonts; the per-file licence and font are in `glyphs/index.json`. Cistercian, Aztec, Etruscan and medieval Hindu-Arabic glyphs are drawn by the builder (CC0). Medieval Hindu-Arabic 4, 5, 7 and the Etruscan signs are **schematic redraws from descriptions, not tracings of any manuscript**. No scans or copyrighted images were used; where a free glyph source was unclear (hieratic, demotic, ghubar, khipu, Tironian numbers, runic calendars) no image was collected.

**Dates and sources.** Dates are as given by the cited sources, mostly Wikipedia and Unicode chart PDFs, with Chrisomalis (2010), Menninger (1969), Ifrah (2000) and Cappelli as scholarly anchors where cited. Wikipedia is not a scholarly citation; entries with a `caveat` field say where I could not confirm a date or assignment (Glagolitic 10/20, Rumi dates, Bakhshali manuscript dating, Siyaq dates, Tironian numerals). Treat those as leads to check.

Rebuild: `python3 scripts27/270_numeral_systems.py` (needs network for fonts and URL checks; `--no-net` skips them), then `271_shape_sheet.py`, `272_build_survey.py`.
