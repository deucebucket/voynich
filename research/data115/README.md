# data115: Symbol Atlas, usage tables, ink-based transcription (round 115)

The plan is `scripts115/PLAN115_ATLAS.md`, and the report is `scripts115/REPORT115_ATLAS.md`. Everything here is geometry and counts. Nothing here is a reading or a meaning.

## Type keys

Every atlas type has a URL-safe key:

| Type | Key | Examples |
|---|---|---|
| EVA letter or bench | the same text | `a`, `ch`, `cth` |
| `@NNN` code | `atNNN` | `@165` -> `at165` |
| the plume `'` | `plume` | |
| compound corpus unit | `cmp_` + the unit | `cmp_qo`, `cmp_tch` |

`font_text` is what to type in a font-v3 family to draw the glyph. For example: `ch`, `@165;`, `'`.

## Files (the workshop sync PUTs them unchanged as `atlas/<key>` records)

All coordinates are page-image fractions × 100000, rounded to integers. `p` is an index into `index.pages`.

### `atlas/index.json` -> record `atlas/index`

```
{ "version": "115.1", "label": ..., "warning": "round 112 clean flag: precision 0.46 ...",
  "pages": ["f1r", ...],                 // book order
  "page_meta": [{"hand": "1", "section": "herbal", "currier": "A", "glyphs": 1234}],   // parallel to pages
  "hands": ["1","2","3","4","5","?"], "sections": [...],
  "hygiene": ["CLEAN","MERGED",...],     // hyg codes index into this
  "types": [ { "key": "ch", "t": "ch", "kind": "base|bench|odd|mark|compound",
               "font_text": "ch", "master": "lig_ch" | null, "placeholder": false,
               "n_corpus": 8723, "n_inst": 9000, "n_clean": 2800,
               "hands": {"1": 100, ...}, "flags": ["rare","unique","placeholder","comment-only","no-instances"],
               "parts": ["t","ch"] (compound only), "outlier_ready": true } ] }
```

### `atlas/inst/<key>.json` -> record `atlas/inst-<key>`

```
{ "key": "ch", "cols": ["id","p","x0","y0","x1","y1","h","hyg","cl","out","conf","wi","wp","wl","word"],
  "rows": [["f1r.1.2", 0, 17000, 12000, 17900, 13500, "1", 0, 1, 0.4, 0.93, 0, 2, 5, "fachys"], ...] }
```

| Column | Meaning |
|---|---|
| `id` | Round-112 instance id |
| `x0..y1` | Glyph window as fractions × 1e5 |
| `h` | Hand |
| `hyg` | Index of the primary hygiene label |
| `cl` | 1 if round 112 flags it clean |
| `out` | Shape-outlier robust z (null when not computed) |
| `conf` | Round 112 CTC posterior |
| `wi` | Word index in the line |
| `wp` | Position in the word |
| `wl` | Word length in glyphs |
| `word` | ZL word |

Rows are sorted clean first, then by outlier score ascending. Compound types list the first component's instance, with the box spanning both components.

### `atlas/usage/<key>.json` -> record `atlas/usage-<key>`

```
{ "key": "ch", "n": 8723,
  "word_pos": {"start": n, "middle": n, "end": n, "alone": n},
  "line_pos": {"labels": ["first","2nd","3rd","middle","3rd-last","2nd-last","last"], "counts": [...], "base": [...]},
  "line_initial": n, "line_final": n, "line_initial_base": N_lines, ...
  "para": {"labels": ["first line","body","last line"], "counts": [...], "base": [...]},
  "heat": [count per page in index.pages order], "heat_base": [glyphs per page],
  "by_hand": {..}, "by_section": {..}, "by_currier": {..},
  "left": [["#", n], ["o", n], ...20], "right": [...20],
  "words": [["chedy", 501, [[p, x0,y0,x1,y1], ...up to 3]], ...50] }
```

`base` arrays hold the same table for all glyphs, so the UI can show expected values. The `words` crops are the union box of the word's round-112 units.

### `atlas/corpus.json` -> record `atlas/corpus`

A compact corpus 10b, `voynich_all`, in the glyph alphabet. Pairs, sequences and the compare-two null are computed from it in the browser.

```
{ "alphabet": ["a","ch",...], "lines": [[p, para_pos(0 first/1 body/2 last), hand, currier, section_idx, [[glyph idx...] per word]], ...] }
```

### `ink_transcription/`

| File | Content |
|---|---|
| `ink115.jsonl.gz` | One line per mapped line: `{line, page, flags, seen_in_training, glyphs: [{t, conf, box: [x0,y0,x1,y1] fractions, src: "match/reader/ink", hyg, zl, rf, v101, tmpl: [top3], f: [flags]}]}` |
| `pages/<page>.json` | The text-layer body for `PUT /api/manuscripts/voynich/pages/<page>/text/ink115` |
| `missed_spots.json` | Flag (a) / (r) spots with class, score and box |
| `disagreements.json` | Flag (b) |
| `which_symbol.json` | Items for the Explore "Which symbol is this?" (`pick`) tasks |
