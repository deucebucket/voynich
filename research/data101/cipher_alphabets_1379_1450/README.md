# Papal-curia cipher signs, 1363-1379 (set `cipher_alphabets_1379_1450`)

Round 101 (#183). Data only: cipher signs with the plaintext values that the source prints above them. Nothing here is compared with the Voynich manuscript, and no meaning is given beyond what the source states.

## Source

Aloys Meister, *Die Geheimschrift im Dienste der päpstlichen Kurie von ihren Anfängen bis zum Ende des XVI. Jahrhunderts* (Paderborn: F. Schöningh, 1906; Quellen und Forschungen aus dem Gebiete der Geschichte 11). Scan: Internet Archive item [`diegeheimschrift00meis`](https://archive.org/details/diegeheimschrift00meis) (Getty Research Institute copy, 484 PDF pages). The printed page is the PDF page minus 16, and the archive.org leaf `n` is the PDF page minus 1 (checked against `page/n186`, printed p. 171).

| Part | Meister pages (PDF) | Source document, per Meister | Date used |
|---|---|---|---|
| Gabriel de Lavinde's key book, keys 1-27 | pp. 171-175 (PDF 187-191) | Vat. Arch. Collect. 393 f. 166-181; heading "Chiffrenschlüssel des Gabriel de Lavinde. 1379." | 1379 (medium: the book's date; single keys are not dated) |
| Oldest vowel system, signs "aus den Armen des H-Zeichen" | p. 13 (PDF 29) | Vat. Arch. Arm. C fasc. 78 nr. 6, "Ein länglicher Papierzettel aus dem XIV. Jahrhundert" (p. 13 n. 3) | 1300-1399 (low: century only) |
| Vowel systems of archbishop Petrus (de Gratia) of Naples, systems of letter-book pp. 25, 36, 99 | p. 16 (PDF 32) | Vat. Arch. Arm. LIII tom. 9; entries of 1363 and 1364 (p. 15) | 1363-1364 (medium) |

## Licence reasoning

Meister died in 1925 and the book was published in 1906, so the text and its printed sorts are public domain worldwide (more than 70 years after the author's death; published before 1931 for the US). The Internet Archive scan adds no rights. The SVG tracings are CC0.

## What was traced, and how

- `scripts101/1017_meister_ciphers.py` renders nothing itself. It reads 500 dpi grey renders (`pdftoppm -r 500 -gray`) of PDF pages 29, 32 and 187-191 (kept in `var/sources/`, which is gitignored) and cuts each printed sign out of its cipher row. The plaintext value is the letter printed above it in the same column (nearest column, with a count check against the expected letter list). The outline is an OpenCV contour (lossless `CHAIN_APPROX_SIMPLE`, even-odd fill). No potrace was used.
- `scripts101/1018_build_cipher_set.py` writes `symbollab_set.json`, `index.json` and `svg/`. It refills every SVG path and compares it with the crop mask. Every one of the 332 matches its mask exactly (IoU 1.000).
- The Lavinde keys traced are 1-5, 8, 12-14, 23, 24 and 26, plus the variant letters that Meister prints in brackets for keys 6 (q), 9 (n, r), 15 (y, z) and 17 (y, z). Also included are the null lists ("nichil habent importare" / "Nichil importantes") of keys 1, 2, 5, 8, 12, 14, 22, 23, 25 and 27. Key 4 differs from plain letters only for l, m and n, so only those three are included.
- Not traced:
  - The anonymous key after no. 28. Meister notes it is "Sehr ähnlich Nr. 13".
  - The nomenclator code groups of keys 13 and 26, which are letter pairs, not signs.
  - The dot vowel systems on p. 14, which are dots only. Meister dates the slip only to the 15th century.
  - The Poncius Stephani figures on p. 14, because the figures are not printed in this copy (blank space).

Counts: 332 signs. Lavinde 1379 gives 294 (234 alphabet signs and 60 nulls). The 14th-century H-sign slip gives 6 (1 upper-row and 5 lower-row signs). Petrus 1363-64 gives 32 (14 upper-row and 18 lower-row signs). All 332 have `pre1450` "yes". The date range is 1300-1399.

## Verification

Each key's crops were laid out in contact sheets and checked sign by sign, by eye, against the 150 dpi render of the same page (rows c1-c6 in the work dir). That check caught and fixed four errors before the build:
- The bracketed variants first picked the "=" sign.
- Key 17's z took in the italic "]".
- Two print specks were taken as nulls in keys 22 and 23.
- A clipped "+" was found under s in Petrus p. 99.

`verified` is true only when the key was checked this way and the SVG matches its crop. Every item passes both.

## Caveats

- **Typeset, not facsimile.** These are Meister's printed sorts, his typographic rendering of handwritten keys. They show the sign inventory and its plaintext equivalences. They do not show the scribe's ductus. Several sorts recur across keys (flag `shared_sort_with_other_keys`).
- **Gaps in the sources.**
  - Key 24 has no sign under x (blank in Meister).
  - For the H-sign slip (e, i, o, u) and Petrus p. 99 (a, e, o), the upper-row sign is printed touching its plaintext letter, so it cannot be cut cleanly. Those signs are skipped. The lower row is complete.
  - In Petrus p. 99, l and r are swapped as plain letters (r for l, l for r), so they are not signs and are not included.
  - The full list is `extraction_problems` in `index.json`.
- **Upper and lower rows.** For the H-sign slip and Petrus, Meister prints two forms under each vowel without naming them. They are kept as "upper" and "lower" rows, with no claim about how they differ.
- **What the set id covers.** The id `cipher_alphabets_1379_1450` was fixed before the sources were known. The contents are all 14th-century (1363-1379 plus the undated 14th-century slip).
- **Simeone de Crema (Mantua, 1401) and the other 15th-century keys** are in Meister's *Die Anfänge der modernen diplomatischen Geheimschrift* (Paderborn 1902). The only full-view copies found are HathiTrust `hvd.hxub2m` and `uc1.b4177709` (rights code `pdus`, public domain in the US only). HathiTrust blocked scripted access (HTTP 403, "Blocked from HathiTrust"), and that block was not bypassed. No archive.org, MDZ or Commons copy and no openly licensed image of the 1401 key was found, so these keys are **not included**.
