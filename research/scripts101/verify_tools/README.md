# Verification helpers (round 101 part A)

Scripts used to build the contact sheets and records in `data101/verification/`. Paths inside them point at the scratch directories of the
session that ran them; adjust before re-running. Contact sheets are not committed (Rziha's are about 32 MB); rebuild them from the scans
(`var/sources/clifton_proceedings_vol7.pdf`, `var/masons/ia07.pdf`, `ia09.pdf`, archive.org `lexiconabbreviat00capp`).

- `hudd_sheets.py`: plate crop beside SVG trace for Hudd marks.
- `rziha_sheets.py`: plate page plus trace sheet per Rziha plate.
- `cappelli_build.py`, `cappelli_sheets.py`: Cappelli sign crop, trace and gloss line per sign; the records in `cappelli_verify.json` were typed after reading the images.
