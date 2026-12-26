# Symbol provenance schema (shared contract, 2026-11-22)

Acceptance standard: every Symbol Lab sign needs documented research behind it.

## Item fields in set JSON files

Set files: `data32/symbollab_sets.json` (list of sets), `data31/merchant_marks/symbollab_set.json`,
and new period sets as `data101/<set_id>/symbollab_set.json` (ONE set object per file:
`{set_id, name, description, items:[...]}`; `svg_path` relative to that file's folder).

Every item keeps the legacy fields `id, name, svg_path, meaning, date (free text), source` and adds
these flat fields (all keys present; null where unknown):

| field | type | rule |
|---|---|---|
| `citation` | str | work, author, edition/year, plate/page/folio/figure number. Specific enough to find the exact image. |
| `url` | str or null | stable URL or archive id (archive.org item + page `n`, Commons file page, HathiTrust id, shelfmark+IIIF). |
| `date_start` | int or null | year. NEVER guessed: if the source gives no date, null. |
| `date_end` | int or null | year (equal to start for a single dated year). |
| `date_basis` | str | what the date is: e.g. "deed/seal date (Hudd)", "paper dated 1392 (Briquet no. 1234: Florence archive)", "style period on plate (Rziha); no calendar date", "script period", "manuscript date 1404-1438 (vellum radiocarbon)", "Unicode block compilation; per-sign attestation not checked", "no date in source". |
| `date_confidence` | "high" / "medium" / "low" / "none" | high = a dated document/object; medium = dated by catalogue or narrow period from a scholarly source; low = broad period / style; none = no date. |
| `date_source` | str or null | citation for the date if different from `citation`. |
| `pre1450` | "yes" / "no" / "unknown" | yes only if date_start (or documented use) < 1450 from a cited source; no if date_start >= 1450 or the form is documented later; else unknown. |
| `licence` | str | licence of the image/tracing (e.g. "public domain (Briquet 1907, author d. 1918)", "SIL OFL 1.1 (font X)", "CC0 (drawn by builder)", "CC BY 4.0 (Wellcome)"). |
| `produced` | str | one of: "traced by agent from scan", "cropped from scan", "rendered from font", "drawn from published geometry", "drawn by builder (schematic)". Append detail after a colon if useful. |
| `verified` | bool | true only if the tracing/rendering was checked against the source image by eye or overlay. |
| `verified_note` | str or null | how checked, or why unverified. |
| `meaning` | str or null | ONLY if a period or scholarly source states it; else null. Later interpretations prefix "later reading: ". |
| `meaning_source` | str or null | citation for meaning. |

Optional: `tags` (list of short strings), `flags` (list of audit flags, e.g. "owner_name_ocr_unchecked").

## API (workshop): symbol body gains optional `provenance` object

The sync tool copies the flat fields above into `provenance: {citation, url, date_start, date_end,
date_basis, date_confidence, date_source, pre1450, licence, produced, verified, verified_note,
meaning, meaning_source, flags}`. The server accepts it as an optional JSON object (string values
<= 2000 bytes, flags <= 20). The Lab reads `provenance` for date filter, badges, sort, the
verified-only filter and the provenance panel. Symbols without `provenance` are "undated" and
"unverified".
