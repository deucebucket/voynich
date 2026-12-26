# Data licences and attribution

This kit redistributes some third-party data and many project-made derivatives. This file lists each source, its licence, whether it is shipped or must be fetched, and the credit line to use. Paths are relative to the `research/` directory. The decisions below are applied by `kit_tools/export_rules.json`; every excluded file is listed with its reason in `kit_tools/alignment.tsv`, and inputs that are fetched or rebuilt are listed with the sha256 of the copy the published results used in `kit_tools/inputs.tsv` (`python3 kit_tools/inputs.py status`). Licences were checked against the primary pages listed below in November 2026. Licences can change; check the linked page before reusing.

The project's own code is MIT (`LICENSE`); its reports, results, labels and project-made data are CC BY 4.0 (`LICENSE-DATA`); see `LICENSING.md`. Third-party material keeps its own licence as listed here. Nothing in this kit assigns a meaning to Voynich text.

## Summary table

| Source | What it is | Where in the kit | Licence | URL | Shipped or fetched |
|---|---|---|---|---|---|
| Zandbergen-Landini (ZL3b) EVA transliteration, via the Hugging Face dataset Ched-ai/voynich-eva | The Voynich text as words, lines and page metadata | `data/eva_words.jsonl`, `data/eva_lines.jsonl`, `data/corpus.json`, and the ZL parts of later data files | CC0-1.0 for the transliteration (voynich.nu statement); the dataset's own annotations CC-BY-4.0 | https://www.voynich.nu/roadmap.html , https://huggingface.co/datasets/Ched-ai/voynich-eva | Shipped, with attribution |
| Beinecke MS 408 page images (Yale University Library) | Crops, overlays, glyph sheets, traced fonts made from the manuscript images | `results*/` images (about 6000 files), `data56/`, `data99/word_crops`, `data99/split_openers`, `pages/` | Yale Open Access: images of public-domain works "may be used by anyone for any purpose" (owner decision 2026-11-28: bundled, with attribution; a `BEINECKE_ATTRIBUTION.md` note sits in each directory holding such images) | https://guides.library.yale.edu/openaccess | Shipped (derived crops only; full-size page images are not in the kit) |
| Yale Digital Collections IIIF manifest for MS 408 | Catalogue metadata | `data10/raw/yale/manifest_2002046.json` | Yale metadata; manifest carries Yale's generic rights notice | https://collections.library.yale.edu/catalog/2002046 | Shipped, with attribution |
| Wikimedia Commons image of f1r | Two small JPEGs | `pages/f1r.jpg`, `pages/f1r-mirrored.jpg` (the source's `pages/f116v-detail.jpg` was a saved HTTP error page, not an image, and is not shipped) | Public domain (Commons PD-Art / PD-old) | https://commons.wikimedia.org/wiki/File:Voynich_Manuscript_(3).jpg | Shipped |
| Project Gutenberg #10657 (Caesar, English translation), #1012 (Dante, Italian), #12699 (Works of Aristotle) | Control texts | `data/caesar.txt`, `data/dante.txt`, `data67/raw/salmon_aristotle_pg12699.txt` and word lists derived from them | Project Gutenberg License (kept in each file header); works are public domain | https://www.gutenberg.org/policy/license.html | Shipped with headers intact |
| The Latin Library (Bede, Caesar) | Latin control texts, raw web pages | `data/bede1.html` .. `bede5.html`, `data10/raw/latinlibrary_caesar/` | No licence stated; the site says it believes the texts are public domain | https://www.thelatinlibrary.com/about.html | Fetched, not shipped |
| Italian Wikisource (Boccaccio, Decameron, ed. Massera 1927) | Italian prose control, raw pages | `data10/raw/wikisource_decameron/` | CC BY-SA 4.0 (compilation); underlying text public domain | https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use | Fetched, not shipped |
| Token lists derived from the three rows above and from Wikisource genre pages | Word sequences, no markup | `data/bede_words.json`, `data/corpora2.json`, `data10/full_texts10.json`, `data20/genres20.json` | Mixed; see "Open questions" | n/a | Not shipped (licence unclear): rebuilt locally by `make data` / the round's build script |
| EEBO-TCP (Culpeper, Pharmacopoeia Londinensis 1653) | Token lists | `data62/culpeper_tokens.json`, `data107/culpeper_clauses.json` | CC0-1.0 (Phase I) | https://creativecommons.org/publicdomain/zero/1.0/ | Shipped, with attribution |
| Cappelli, Lexicon abbreviaturarum (1901) | Tracings of printed abbreviation signs | `data45/cappelli_abbrev_signs/`, `data61/apothecary_hand/`, `data101/cappelli_retrace/` | Public domain (author d. 1949, 1901 print) | https://archive.org/details/lexiconabbreviat00capp | Shipped, with attribution |
| Rziha, Steinmetz-Zeichen (1881/1883) | Mason's marks | `data32/masons_marks/`, `data32/masons_grids/` | Public domain (author d. 1897) | https://archive.org/ (Getty Research Institute copy) | Shipped, with attribution |
| Hudd, Bristol Merchant Marks (1911) | Merchant marks | `data31/merchant_marks/` | Public domain (author d. 1920) | https://catalog.hathitrust.org/Record/008568066 | Shipped, with attribution |
| Homeyer, Haus- und Hofmarken (1870) | House marks | `data101/hausmarken_homeyer/` | Public domain (author d. 1874) | https://archive.org/details/diehausundhofma00homegoog | Shipped, with attribution |
| Briquet, Les filigranes (1907) | Watermarks | `data101/watermarks_briquet_1350_1450/` | Public domain (author d. 1918) | https://archive.org/details/BriquetLesFiligranes1 | Shipped, with attribution |
| Meister, Geheimschrift der paepstlichen Kurie (1906) | Cipher signs | `data101/cipher_alphabets_1379_1450/` | Public domain (author d. 1925) | https://archive.org/details/diegeheimschrift00meis | Shipped, with attribution |
| Berthelot and Ruelle, Collection des anciens alchimistes grecs (1887) | Alchemical sign plates | `data99/alchemical_dated/`, `data101/greek_alchemical_signs/` | Public domain (authors d. 1907, 1912) | https://archive.org/details/collectiondesanc01bert | Shipped, with attribution |
| Penn Libraries via OPenn (LJS 226, 215, 300, 174) | Crops and traces of astrological signs and bastarda letters | `data101/astro_signs_latin_1350_1550/`, `data101/bastarda_ljs174/` | Images Public Domain Mark 1.0; catalogue metadata CC BY 4.0; tracings CC0 | https://openn.library.upenn.edu/ReadMe.html | Shipped, with attribution |
| Wellcome Collection MS.683 and MS.542 | Crops of apothecary signs | `data61/apothecary_hand/` | Public Domain Mark (item level) | https://wellcomecollection.org/works/t37je3ma/items | Shipped, with attribution |
| Noto fonts, Junicode, Jomolhari, Padauk, Google Fonts blackletter faces, Gregorio fonts | Glyph outlines rendered to PNG/SVG | `data27/glyphs/`, `data32/`, `data45/` | SIL Open Font License 1.1 (Droid: Apache-2.0) | https://openfontlicense.org | Renderings shipped; fonts not shipped |
| Project fonts (Voynich Workshop v3, alphabet variants) | Fonts traced from Beinecke images | `results95/font_v3/fonts/`, `results114/fonts/` | SIL OFL 1.1 (declared in the font files) | https://openfontlicense.org | Shipped with OFL.txt |
| Project fonts (EVA fonts, round 30) | Fonts traced from Beinecke images | `results30/` | CC0 (declared in `results30/README.md`) | https://creativecommons.org/publicdomain/zero/1.0/ | Shipped |
| Facts from voynich.nu and Wikipedia | Notes on later writings and prior research | `data24/later_writings.json` (`data26/prior_research_by_page.json` is not shipped: it names the owner) | voynich.nu: free use with acknowledgement; Wikipedia text CC BY-SA 4.0 | https://www.voynich.nu/roadmap.html | Shipped, with attribution |
| Worldwide corpus manifests | Metadata and short samples only | `data15/*.json`, `data15/AMERICAS_SOURCES.md` | Records each source's licence (CC0, CC BY, CC BY-SA, CC BY-NC-SA, CC BY-NC-ND, MPL-2.0) | https://ebible.org , https://universaldependencies.org | Metadata shipped; corpora not shipped |

## Not shipped (fetch or rebuild)

| Item | Why | How to obtain |
|---|---|---|
| `data/bede1.html` .. `data/bede5.html` | Latin Library gives no licence for its pages | Download `https://www.thelatinlibrary.com/bede/bede1.shtml` through `bede5.shtml` and save as `data/bede1.html` .. `data/bede5.html`. Then run `python3 scripts/02_baseline_stats.py` and `python3 scripts2/10_build_corpora2.py` if you want round 1-2 numbers. |
| `data10/raw/latinlibrary_caesar/` | Same | `python3 scripts10/fetch_raw10.py` |
| `data10/raw/wikisource_decameron/` | CC BY-SA share-alike on redistributed adaptations; bulky | `python3 scripts10/fetch_raw10.py`, then `python3 scripts10/01_build_corpora10.py` to rebuild `data10/corpora10.json` and `data10/full_texts10.json` |
| `results153/*.png` | Cut from e-codices images; e-codices sets terms per holding library, often non-commercial (for example CC BY-NC-ND for the St. Gallen Stiftsbibliothek) | `python3 scripts153/1531_proposal_h_gothic_stroke_onset.py` downloads the IIIF images itself. Follow each library's terms. The numeric results in `results153/eval_153.json` are shipped. |
| `results22/rohonc/` | The Rohonc Codex images behind it are not documented in the tree, so their licence is unknown | `python3 scripts22/224_rohonc_demo.py` with your own Rohonc images |
| `data38/celsus_tokens.json` | LacusCurtius pages are public domain only when marked with one asterisk in the URL; not confirmed for these pages | `python3 scripts38/380_fetch_celsus.py` |
| Heidelberg charter tracings (5 SVGs in `data101/notarial_signs_1350_1450/svg/`) | Public Domain Mark recorded by the project but not independently confirmed | Optional. Trace from the Heidelberg University Library charters Urk. Barth 25, 42, 56, 58, 84 if you confirm the licence. |
| `data/bede_words.json`, `data/corpora2.json`, `data10/full_texts10.json`, `data20/genres20.json` | Derived from Latin Library / Wikisource text; licence unclear | `make data` (`kit_tools/inputs.py build`), `python3 scripts20/10_build_genres.py` |
| `data31/merchant_marks/index.json` | One field copies text from an unlicensed parish-council PDF | Not available; the merchant-mark images and other files of `data31/` are shipped |
| `data156/exemplars/` crops from Yale (Beinecke, Marston), Trinity College Cambridge R.15.21 and Wikimedia Commons | Licence unverified for these sources | Re-fetch each crop from its `iiif_region_url` in `data156/exemplars/manifest.csv` (shipped). Crops from OPenn/Penn (Public Domain Mark), Wellcome (PDM), e-codices items whose manifest states CC0 or CC BY-NC 4.0 are shipped; CC BY-NC 4.0 items may be reused only non-commercially and with attribution to the holding library. |
| Everything else not in git (`data10/corpora10.json`, `data11/corpora/`, `data15/corpora/`, `ledger/sources/`, ...) | Large or third-party | Listed in `kit_tools/inputs.tsv` with how to obtain each file (`url:`, `build:`, or `mirror` when no public fetch script exists) |
| Binary pickles (`*.pt`, `*.pkl`) | Cannot be text-verified and execute code when loaded | Not available in the kit |

## Attribution text

Use these credit lines when reusing the material.

**Voynich transliteration.** "EVA transliteration ZL3b by Rene Zandbergen and Gabriel Landini, published at https://www.voynich.nu under CC0. Page metadata and word table from the Hugging Face dataset Ched-ai/voynich-eva (CC-BY-4.0 for the dataset's annotations), https://huggingface.co/datasets/Ched-ai/voynich-eva."

**Voynich manuscript images.** "Voynich Manuscript, Beinecke MS 408, Beinecke Rare Book & Manuscript Library, Yale University. Images used under the Yale University Library Open Access Policy (https://guides.library.yale.edu/openaccess). Crops, overlays and traced fonts in this kit are derived by the project."

**Project Gutenberg texts.** "This eBook is from Project Gutenberg (https://www.gutenberg.org), used under the Project Gutenberg License. Keep the header and licence text that are inside each file." Ebooks: #10657 Caesar (English, W. A. McDevitte), #1012 Dante, La Divina Commedia, #12699 The Works of Aristotle the Famous Philosopher.

**Wikisource and Wikipedia.** "Text from Italian and other-language Wikisource, and facts from Wikipedia, contributors to Wikimedia projects, licensed CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/. Changes: tokenised and cleaned." Applies to `data10/full_texts10.json` (Decameron part) and `data20/genres20.json` if you ship them.

**EEBO-TCP.** "Text from the Text Creation Partnership (EEBO-TCP Phase I, A35381, Culpeper, Pharmacopoeia Londinensis, 1653), CC0."

**OPenn / Penn Libraries.** "University of Pennsylvania Libraries, LJS 226, LJS 215, LJS 300, LJS 174, in the Public Domain (Public Domain Mark 1.0), via OPenn, https://openn.library.upenn.edu. Catalogue descriptions: CC BY 4.0, University of Pennsylvania Libraries." Tracings are CC0.

**Wellcome Collection.** "Wellcome Collection, MS.683 and MS.542, Public Domain Mark."

**Internet Archive scans of printed works.** "Scans from the Internet Archive (Getty Research Institute and Google-digitised copies). The printed works (Rziha 1881/83, Hudd 1911, Homeyer 1870, Briquet 1907, Meister 1906, Berthelot and Ruelle 1887, Cappelli 1901) are in the public domain; the tracings are mechanical reproductions and add no claim."

**Fonts used for glyph renderings.** "Glyph outlines rendered from fonts licensed under the SIL Open Font License 1.1: Noto Sans Symbols, Noto Sans Runic and other Noto fonts (Google, https://notofonts.github.io), Junicode (Peter S. Baker), Jomolhari, Padauk, Pirata One, UnifrakturMaguntia, UnifrakturCook, Texturina, Grenze Gotisch, Fruktur (Google Fonts), and the Gregorio project fonts gregall, grelaon and greciliae (https://github.com/gregorio-project/gregorio)."

**Project fonts.** "Copyright 2026 The Voynich Workshop project contributors. Glyph outlines traced from the Beinecke Library's open-access images of MS 408. SIL Open Font License 1.1." The OFL text must travel with the fonts: the OFL text is at `licenses/OFL-1.1.txt` (the research tree is kept byte-identical to the source, so the licence file sits at the repository root instead of next to the fonts).

## Results and data withheld for privacy

Results and data files are shipped byte-identical to the source, or as REDACTED copies in which only string
values changed (the owner's name, a local path or a private link removed) and every number was checked to be
identical (`kit_tools/check_numbers.py`), or not at all. Files that quote the owner's own words as part of
the recorded criteria are not shipped. Withheld files are counted by reason, without their names, in
`kit_tools/excluded_summary.tsv`. The owner's labels themselves are published in cleaned form in
`data/human_labels/`.

## Bundled inputs (`inputs/bundled/`)

`inputs/bundled/` holds 567 input files that the source repository keeps outside git and that the kit ships
so the rounds that read them can run: the project's OCR text of six printed books of 1584 to 1887 (public
domain; listed in `research/data15/AMERICAS_SOURCES.md`) and one project-made control-print transcription
(`results22/work/control_print/`). The OCR text and the transcription are project work, CC BY 4.0. Every
file is listed with its sha256 in `kit_tools/inputs.tsv` (obtain `bundled`); `make data` copies them into
place.

## Decisions and remaining licence notes

1. **Latin Library derivatives** (`data/bede_words.json`, `data/corpora2.json`, `data10/full_texts10.json`, `data20/genres20.json`): public-domain works, no licence stated by the site for its compilation. Currently not shipped (rebuilt locally). They are not shipped; `make data` rebuilds them.
2. **CC BY-SA content**: if the Wikisource-derived files are later shipped, they must carry the CC BY-SA 4.0 notice, and the share-alike terms apply to those files.
3. **Yale images** (decided 2026-11-28). Why MS 408 is shipped while other Yale manuscripts are not: both carry the same generic rights notice in their IIIF manifests, but MS 408's crops are shipped on the strength of Yale's open-access policy for public-domain works, which the project accepted for this manuscript; for the other Yale manuscripts (round 156) no per-manuscript decision has been made, so they stay withheld. The Beinecke MS 408 crops, overlays, glyph sheets and traced fonts (about 6,000 files) are bundled under Yale's open-access policy for public-domain works (<https://guides.library.yale.edu/openaccess>), credited "Beinecke Rare Book and Manuscript Library, Yale University, MS 408", with a `BEINECKE_ATTRIBUTION.md` note next to them. Yale states it cannot confirm the status of individual images. The round-156 exemplars from other Yale manuscripts (Beinecke, Marston) stay withheld because their manifests carry only Yale's generic rights notice; they can be re-fetched from the IIIF URLs in `data156/exemplars/manifest.csv`.
4. **Hugging Face dataset licence versus upstream**: the dataset card says the transliteration fields are CC0 as stated by voynich.nu and its annotations CC-BY-4.0; the ZL file itself has no licence header.
5. **Heidelberg charters**: the Public Domain Mark recorded for five notarial-sign tracings could not be confirmed; those five files are withheld.
6. **e-codices CC BY-NC 4.0 crops** (round 156): non-commercial terms bind reusers; compatible with redistribution here, they keep their own licence and are not relicensed by the repository's CC BY 4.0 (see `LICENSING.md`).
