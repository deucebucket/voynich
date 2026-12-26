# Multispectral imaging and other physical examination

**Year:** 2009 (McCrone ink analysis), 2014 (Lazarus Project imaging), 2024 (images released and analysed)
**Status:** supported for what was imaged; ten pages, not the whole book

## Citation
- The Lazarus Project (R. L. Easton Jr, G. Heyworth and colleagues), multispectral imaging at the Beinecke Library, 2014. Ten pages: 1r, 8r, 17r, 26r, 47r, 70v1, 71r, 93r, 102v1, 116v.
- L. F. Davis, "Multispectral Imaging and the Voynich Manuscript", *Manuscript Road Trip* blog, 8 September 2024, https://manuscriptroadtrip.wordpress.com/ (first release and analysis of the images). No DOI; not peer reviewed.
- McCrone Associates, "Materials analysis of the Voynich Manuscript", report to the Beinecke Library, 2009 (hosted by the Beinecke).
- Summary coverage: Language Log, https://languagelog.ldc.upenn.edu/nll/?p=65930 ; The Art Newspaper, 25 September 2024.

## Exact claim
1. On f1r, imaging shows three columns of letters in the right margin: Roman alphabets set beside Voynich characters, an early attempt at a substitution key. Davis attributes the handwriting to Johannes Marcus Marci (owner in the 1660s). She states the columns will probably not help decipherment.
2. The erased ownership inscription of Jacobus Sinapius ("Jacobi à Tepenecz") on f1r is confirmed.
3. No hidden or erased earlier text was found under the Voynich text on the imaged pages.
4. (McCrone) The text ink is iron-gall ink; pigments are consistent with the period; no modern materials.

## Method
Images under about a dozen wavelengths from ultraviolet to infrared, combined by statistical image processing; paleographic comparison for the attribution. Ink: polarized light microscopy, XRD, SEM-EDS on small samples.

## Data and transcription
Images of ten pages. Ink samples from a few folios (among them 26 and 47).

## Controls run
Standard imaging calibration. The handwriting attribution has no blind test.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | no | Multispectral imaging is validated on known palimpsests |
| 2 | No own-shuffle baseline | no | Not applicable |
| 3 | Single run, no variance | yes | One imaging session, one analyst for the attribution |
| 4 | Mismatched controls | no | Not applicable |
| 5 | Train/test leakage | no | Not applicable |
| 6 | Saturating / ill-posed metric | no | Not applicable |
| 7 | Narrow operationalization | yes | Ten pages of about 230. "Not a palimpsest" is established for those pages and inferred for the rest from ordinary inspection |
| 8 | Transcription dependence | no | Not applicable |
| 9 | Overclaiming | no | Davis is explicit about limits; some press coverage was not |
| 10 | Multiple comparisons | no | Not applicable |

## Later work
- Stolfi's retouching observations (darker ink over fainter strokes on some pages, listed in the README) are a separate matter from undertext and are not settled by these images.
- No further imaging campaign has been published.

## Overlap with this project
- The README says: "Not a palimpsest: multispectral analysis shows the vellum was never written on before." Round 9 says imaging "has found no erased or overwritten undertext, so the literal pen-and-pencil version is excluded". Both go beyond the evidence. The imaging covers ten pages. The correct statement is that no undertext was found on the ten imaged pages and none is visible elsewhere to the eye or under UV.
- The README's claim that f1r was among the pages retouched in darker ink is compatible with the imaging but not tested by it.

## Retestable?
No, not with repo data. The released images are public, so someone with imaging skills could re-examine them; `pages/` in this repo holds only ordinary photographs of f1r and f116v.

## Retest priority
**None.** Action for the project: soften the two sentences quoted above.

## Source check
Page list, Marci attribution and Davis's own caution confirmed by web search today (Language Log, The Art Newspaper, Hackaday, Boing Boing). The blog post itself and the McCrone report were not fetched; their details are from memory.
