# Astrological sign forms in dated Latin manuscripts, 1350-1550 (set `astro_signs_latin_1350_1550`)

Round 101 (#183). Data only. Nothing here is compared with the Voynich manuscript, and no meaning is given beyond the sign's own name. The set follows a project hypothesis about astrological signs in the manuscript [project hypothesis, see Research Questions in the ledger]. The aim is a set of period forms, with dates and sources, that later comparisons can use.

## What is in the set

60 outlined forms: 12 zodiac signs from one 1350-1450 manuscript, and 48 forms (signs, planets, dragon marks) from two 1450-1550 manuscripts. `verified` is true for 43, false for 17 whose outline is not clean (each says why in `verified_note`; the crop is still good).

| Tier | Manuscript | Date and basis | Signs outlined |
|---|---|---|---|
| 1350-1450 | Philadelphia, Penn Kislak Center, **LJS 226**, horoscope template (catalogue f. 3v), England | ca. 1410, **low** confidence (1400-1420 used). Catalogue date taken from a later note naming a "manuscript book dated 1410"; the leaf itself has no colophon or dated table | all 12 zodiac signs, 1 each |
| 1450-1550 | **LJS 215** (Scientific miscellany by Imbert Feutrier), France | **1511, high**: signed and dated by the scribe (f. 225v-226r per catalogue) | zodiac: 11 signs x 3 and Leo x 2, from three horoscope charts; planets: Saturn 3, Jupiter 3, Sun 1, Mars 2, Venus 2 |
| 1450-1550 | **LJS 300** (Calendarium and ephemerides, Lambach?), Upper Austria | 1474-1506, **medium**: copy of Regiomontanus's Calendarium (printed 1474), ephemerides 1480-1506, watermark 1467-75; the catalogue says ca. 1500; no colophon date | dragon's head and tail cell marks, 1 each |

Counts by sign are in `index.json`. Images are Public Domain Mark (OPenn, Penn Libraries); catalogue metadata is CC BY 4.0; the tracings are CC0. Source records: `https://openn.library.upenn.edu/Data/0001/html/ljs226.html`, `.../ljs215.html`, `.../ljs300.html`. The masters are `data/master/<id>.tif` on OPenn (ids in each item's `citation`).

## How it was made

`scripts101/1019_astro_signs.py` (with `astro_trace_lib.py`) crops each hand-placed box from the OPenn master TIFF, subtracts a local background to get an ink mask, and traces it to an SVG with `potracer` (a pure-Python port of potrace; the potrace binary was not installed). The set's `produced` field gives the IoU of the re-rendered SVG against the mask (minimum 0.93, median 0.96). Crops and masks are in `crops/` (`<id>.png`, `<id>_mask.png`), SVGs in `svg/`, the overview in `contact.png`. Run it with `python3 -I scripts101/1019_astro_signs.py --src DIR` where DIR holds the TIFFs.

How a sign is named: the sign name is **not** read from a label beside the glyph. In LJS 215 and LJS 226 the signs stand round a 12-house diagram, and each glyph is named from its place in the zodiacal order round the chart (Gemini is the II form in both; the rest follow from it, and the same order gives the same form in every chart). The planets of LJS 215 sit in unlabelled "natura" columns of a star table, and are named by their standard form (the 4-shaped Jupiter, the h-shaped Saturn, the circle-and-arrow Mars, the circle-on-cross Venus, the circle-with-dot Sun). The two dragon marks are the cell marks in the "Caput draconis" and "Cauda draconis" columns of LJS 300's table of dignities. Glyphs are shown as written on the page; in LJS 226 those outside the square are turned with their side, and nothing was rotated.

## What was not found, and what was checked

- **No planet forms, node forms or aspect signs in the 1350-1450 tier.** In the 1350-1450 tier only LJS 226 yielded glyphs, and its leaf has signs but no planets.
- **Moon, Mercury and aspect signs (conjunction, opposition, trine, square, sextile) are not in the set.** The Mercury form in LJS 215 could not be told from a Venus variant. No aspect sign was met on the pages looked at. These pages were not searched exhaustively: LJS 215 has 283 leaves and was sampled every 12th image.
- **Written as words, numbers or pictures only (no glyph forms on the leaves examined):** Wellcome MS.8932, folding almanac, c. 1415-20 (planetary-hour table and eclipse diagrams use names such as Sol, luna, mars, ven, Satur and numbers; the Zodiac Man labels are abbreviated words, with pictures); Penn LJS 361, Naples 1327; Penn LJS 174, Alfonsine tables, Prague 1401-04 (sampled; the "g/m" column heads are degree and minute marks, not sign marks); Penn LJS 463, Buchau 1443 (zodiac as pictures in medallions); Penn LJS 449, ca. 1446 (zodiac and planets as names, letters and numbers in the spheres). LJS 226 f. 4r (circular zodiac calendar) also uses names.
- **Blocked, not bypassed:** Princeton catalogue `https://catalog.princeton.edu/catalog/99114193693506421` (bot-detection page; astronomical tables dated 1394) and Bodleian archive record `https://archives.bodleian.ox.ac.uk/repositories/2/archival_objects/174092` (Savile 39, probably 1436; Anubis access-denied page). Neither was examined, so those two are open leads, not negatives.
- **Seen in catalogues only, not opened:** Beinecke MS 448 (astrological tables, Italy, 1500-50; its record mentions yellow colour added to "astrological signs"; the Yale rights statement is generic, not an open licence) and Beinecke MS 1274 (c. 1470-1530); Morgan M.785 (Bruges, 1403 or earlier); the Wenceslas codex (Vienna, ONB, c. 1400). These are the next places to look for a second 1350-1450 manuscript.
- **Not looked at:** Wellcome MS.40 and MS.39 (folding almanacs, not checked), BL, e-codices, Gallica, BSB; the Somer and Nicholas of Lynn Kalendaria. Wellcome's own catalogue search returned no Latin sign-glyph manuscript.

So the 1350-1450 tier is thin: one catalogue-dated manuscript, one hand, one instance per sign. Secure-dated manuscripts with sign glyphs and open images in that tier were not found in this pass (LJS 174, which is secure at 1401-04, shows words and abbreviations on the pages examined).

## The folio labels

OPenn's per-image labels in its HTML index run one image late for these three manuscripts (for example, the horoscope square is image `0193_0007`, labelled "fol. 4r" in the index but catalogued as f. 3v; LJS 300's December page, image `0182_0022`, bears the pencil number 11 and is listed as 11v). Items therefore cite the OPenn image number, and give the folio only as "catalogue f." where the catalogue states it.

## Context for the Voynich comparison (no reading)

The Voynich manuscript has a zodiac section on folios **f70v to f73v** (the circular diagrams, with pictures and labels). Those pictures and their labels are the context for these period forms. This set makes no claim about them, reads nothing, and assigns no meaning to any Voynich mark.

## Fields

`symbollab_set.json` follows the provenance format of `data101/cipher_alphabets_1379_1450/`: `date_start`/`date_end`, `date_basis`, `date_confidence`, `date_source`, `pre1450`, `tier` ("1350-1450" or "1450-1550"), `licence`, `produced`, `verified`/`verified_note`, `meaning` (the sign's name), `meaning_source`, `tags`, `flags`. Flags: `hand_boxed`, `identified_by_form_and_position`, `mask_not_clean`.
