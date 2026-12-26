# Handwritten apothecary / weight signs (shapes only)

Reference shapes for the signs of the pound (libra), ounce (uncia), dram (drachma) and scruple (scrupulus), cut from images of real
manuscripts and from Cappelli's drawn tables. Shapes only; no claim about any other manuscript. Built by `scripts61/615_build_apothecary_signs.py`
(`index.json` lists id, sign, manuscript, folio, date, image URL, page URL, licence, box, note for every item).

## Sources and licences
- **Wellcome Collection MS.683**, Latin medical recipes, North-East Italy, mid 15th century (pre1450: "partly"); f. 36r (canvas 0081), pencil foliation 36.
  IIIF image `b18403931_ms_683_0081`. Public Domain Mark 1.0. https://wellcomecollection.org/works/t37je3ma/items
- **Wellcome Collection MS.542** (Miscellanea Medica XVI), English textura hand, early 15th century (pre1450: "yes"); f. 84r (canvas 0181).
  IIIF image `b19608767_MS_542_0181`. Public Domain Mark 1.0. https://wellcomecollection.org/works/v5knje8b/items
- **Cappelli, Lexicon abbreviaturarum** (Leipzig 1901), Internet Archive `lexiconabbreviat00capp`, "Konventionelle Zeichen" pp. 419, 423-425.
  These are Cappelli's HAND-DRAWN imitations of medieval forms (1901 drawings, glosses "XV", "XV f." = 15th c. / second half), not photographs; pre1450 = "partly"
  (the early "uncia VIII" form is 8th c.). Public domain.

## How cut
Full-resolution image cached once in `_raw/` (untrusted data), hand-chosen box per sign, background flattening (Manuscripts only), Otsu threshold, 3x3 close,
keep the components centred in the box and larger than 25% of the biggest one (drops neighbouring letters and dots), then `png/` (ink black on white) and `svg/`
(outline trace via `scripts45/lib45.py`). `sheet.png` is the contact sheet; `symbollab_set.json` is the Symbol Lab set (svg_path relative to `data32/`).

## Caveats
- **Only libra (3 manuscript, 1 Cappelli) was found as a distinct handwritten form in the manuscript images.** In both Wellcome hands the ounce and dram are written
  with one z-shape (the "z-form"), whose reading depends on the recipe context; those items are labelled `other`, not guessed as uncia or drachma.
- Drachma, uncia and scruple appear separately only in Cappelli's drawings (drachma x2, scruple x1, uncia x3). No handwritten scruple was found in a manuscript image.
- Libra items `w683_36r_libra_b` and `_d` are heavy (thick, blotchy ink after thresholding); `w542_84r_zform_*` crops include a heavy head blob. Check `png/` against `image_url`.
- No printed fonts were used.
