# glyphs: page images to glyph classes, a font and a machine-readable transcription

A generic tool. It takes page images of any script, cuts them into glyph candidates, groups the
candidates into classes by shape, builds a TrueType font with one glyph per class, and writes a
transcription in which every glyph is a class ID and a Private Use Area character. It needs no
knowledge of the script and assigns no meaning or sound to any class. Nothing in the code refers
to a particular manuscript; everything manuscript-specific comes from the manifest.

CPU only, at most 4 worker processes or threads.

## Dependencies

Python 3 with:

| Package | Used for | Tested with |
|---|---|---|
| numpy | everything | 2.4.4 |
| opencv-python (`cv2`) | image operations, connected components, contours | 4.13.0 |
| Pillow | reading images | 12.3.0 |
| scipy | line peaks, Ward linkage | 1.17.1 |
| scikit-learn | PCA, k-means, HDBSCAN, adjusted Rand index | 1.8.0 |
| threadpoolctl (installed with scikit-learn) | thread cap | |
| fontTools | writing the TTF | 4.63.0 |

All were already installed here; nothing was added. Install what is missing with
`pip install --user numpy opencv-python pillow scipy scikit-learn fonttools`.
`potrace` is not needed (it was not installed); outlines come from OpenCV contour tracing.

## Use

```
python3 tools/glyphs/cli.py run --image page1.png --image page2.png OUTDIR [--k 60] [--name "My Script"]
python3 tools/glyphs/cli.py run MANIFEST.json OUTDIR
python3 tools/glyphs/cli.py align OUTDIR/transcription_auto.json REFERENCE.json agreement.json
```

A script that starts worker processes must guard its entry point with `if __name__ == "__main__":`.

Manifest:

```json
{"name": "Font family name",
 "pages": [
   {"id": "p1", "image": "scan1.png"},
   {"id": "p2", "image": "scan2.jpg", "crop": [x0, y0, x1, y1], "scale": 3.0},
   {"id": "p3", "darkness_npz": "p3.npz", "lines": [{"id": "p3:1", "cy": 512.0, "pitch": 76.0, "x0": 300, "x1": 2100}]}
 ],
 "params": {"segment": {"thr_rel": 0.45}, "k": null, "seed": 0}}
```

- `image`: lines are detected by the tool (`lines.py`).
- `darkness_npz` + `lines`: the caller supplies a deskewed darkness map (array `d`, uint8, 255 = ink) and the line geometry. Use this when lines are already mapped to a transcription.
- `params.segment`: any key of `segment.DEFAULTS`. `params.k` forces the number of classes; otherwise it is picked from the stability curve.

## Output (in OUTDIR)

| File | Content |
|---|---|
| `<font_file>.ttf` | one glyph per class at U+E000 + class number; glyph names `c000`, `c001`, ... (largest class first) |
| `glyphs.json` | per class: id, codepoint, count, prototype image path, medoid location, example members, mean width, font metrics |
| `transcription_auto.json` | page -> line -> word -> glyph: class id, codepoint, confidence, box; plus the PUA text of each word and line |
| `cluster_report.json` | counts, the stability of k, the HDBSCAN cross-check, what the second segmentation pass did |
| `classes_overview.png`, `sheets/cNNN.png` | contact sheets: all prototypes; per class the prototype (framed) and up to 160 members |
| `prototypes/cNNN.png` | the prototype image of each class |
| `glyph_store.npz` | all normalised glyph images with class, confidence, page, line, word, box |

## Stages

| Module | What it does |
|---|---|
| `imageprep.py` | luminance -> darkness map: (background - gray) / background, background by grey closing |
| `lines.py` | deskew and line detection by projection profile; all sizes are relative to the median glyph height |
| `segment.py` | line -> words (gaps of the x-height band wider than `word_gap` x-heights) -> glyph candidates (connected components; stacked components merged). Records possible cuts inside a candidate: valleys of the column profile at most `cut_max` stroke widths deep, each with confidence 1 - valley / lower neighbouring peak. A white gap is a boundary of confidence 1 |
| `describe.py` | 56x56 image (x-height = 16 px, line centre on row 32, so size and vertical position are kept); features: HOG (4 px cells, 9 bins), half-resolution pixels, width/height/top/bottom in x-heights |
| `cluster.py` | PCA(40) -> k-means micro-clusters -> Ward tree over their centres -> cut at k. `stability`: refits on 80% subsamples, mean pairwise adjusted Rand index per k. `pick_k`: largest k within 0.03 of the best stability. HDBSCAN count as a cross-check |
| `resegment.py` | which recorded cuts to apply. Shapes that occur often as gap-separated candidates are "known shapes". A known shape most of whose members split into known shapes is a compound and is always cut; any other known shape is never cut; a rare blob takes its cheapest option |
| `font.py` | prototype (mean image of the class core, or the medoid if the mean is too blurred) -> upsample 8x, smooth, threshold -> contours -> Douglas-Peucker -> TrueType outlines (1000 units/em, x-height 450) |
| `transcribe.py` | the JSON transcription; glyph confidence = class confidence x weaker boundary confidence |
| `align.py` | agreement with a reference transcription: many-to-many alignment (1:1, 1:2, 2:1, 1:0, 0:1) learned by hard EM, class -> unit table, held-out decoding error, and a permuted-reference null |
| `sheets.py` | contact sheets |
| `pipeline.py`, `cli.py` | the stages chained; the command line |

## Limits

- Segmentation is by ink connectivity plus valley cuts. Glyphs written touching are separated only where both halves are shapes that also occur alone. A pair that always touches becomes one class.
- A glyph made of two detached strokes side by side becomes two candidates.
- Classes are shape classes. One letter in two type sizes, or with two written forms, becomes two or more classes; two letters that differ by a small mark may share one.
- The number of classes is a choice. The stability curve says which values of k give repeatable classes; it does not say which k is the script's alphabet.
- Below about 15 px of x-height the features carry little; enlarge small images with `scale` (this adds no information).
- Line detection expects roughly horizontal lines of one column. Use `crop` or supply `lines` for anything else.
- The font is a set of average shapes. It makes the transcription displayable; it is not a palaeographic reconstruction.
