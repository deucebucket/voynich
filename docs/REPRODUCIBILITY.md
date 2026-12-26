# Reproducibility

## How a round is checked

`python3 reproduce.py --round <key>` runs the round's scripts in a shadow copy of `research/` whose
results directories start empty, then compares every JSON value with the committed results:
numbers within a relative tolerance of 1e-6 (per-round overrides in `kit_tools/rounds.json`), strings
and structure exactly; keys that only record run metadata (times, host, versions) are ignored.
Verdicts: MATCH (EXACT when bit-identical), DIFF, ERROR, TIMEOUT, NO-OUTPUT, NO-REFERENCE (no committed results JSON to compare), NEEDS-INPUT (an input the kit does not ship), SKIPPED.

`PYTHONHASHSEED` is set to 0 for every run, so that scripts that iterate over Python sets of strings
behave the same on every run. This does not repair scripts that used the salted built-in `hash()` when
the published numbers were produced: those numbers cannot be regenerated (see below).

## Known non-reproducible rounds

| Round | Problem | Where it is documented |
|---|---|---|
| 154 | The barcode simulator seeds its draws with Python's salted built-in `hash()`, so the published slot-balance values change from run to run; neither `PYTHONHASHSEED=0` nor `=1` reproduces them. | `research/REPORT172_SLOT_ORDER_HEAD_TO_HEAD.md` (reproduction table and verdict section); source issue #684 |
| 157a | Same cause (`1572_m5_rerun_157a.py`); the rerun gives different D values and a different verdict token. | same |

| 42 (adoption.json only) | `421_seriation.py` permutes sections in the order of a Python set of strings with one shared random generator, so the permutation p-values depend on the unrecorded PYTHONHASHSEED of the published run (e.g. `/VW/p` 0.00890 vs 0.00700). The other result files of round 42 match exactly. | `kit_tools/rounds.json`; found during the kit's pre-release review |

The same pattern (iterating a `set` of strings while drawing from one random generator, or using `hash()`)
may affect other rounds that have not been re-run yet; a DIFF limited to permutation p-values or simulator
draws is the first thing to check for it.

A few committed results files are withheld from the kit because they quote the owner's words (counted in
`kit_tools/excluded_summary.tsv`); those files cannot be compared, and `reproduce.py` compares the round's
remaining files. Results files shipped as REDACTED copies differ from the source only in string values
(name, path or link removed; every number identical), so a fresh run can show a string DIFF in exactly those
values.

## Inputs

`kit_tools/inputs.tsv` lists every input that is not shipped, with the sha256 of the copy the published
results were computed from. `python3 kit_tools/inputs.py status` shows which are present and verified.
If an upstream page changed since the published run (a fetched file with a different sha256), results
built from it may differ and `reproduce.py` will show where.


## Full run over every round (partial run, 2026-11-29)

**Status: partial run.** Every one of the 185 rounds that `reproduce.py --list` shows was run once from a
clean clone (Python 3.14.6, `pip install -r requirements.txt`, inputs from `make data` only, no mirror), on a
16-core machine shared with other jobs (load average 40 to 100 for most of the run). Rounds whose first
attempt failed for a kit reason (missing arguments, an undeclared input, a comparison problem) were fixed in
`kit_tools/rounds.json` and rerun; the run was then stopped before every rerun had finished. Rows marked
"declared in rounds.json (not rerun ...)" are classified from the round's declared missing input; rows for
reruns that were stopped keep the first attempt's result. Time limits were 5,400 s per round (10,800 s for
reruns), so TIMEOUT here means "did not finish on this loaded machine", with the idle-machine estimate in
the note where one is known. No run reported a disk-full or I/O error.

What the counts mean for a reader: about a quarter of the rounds reproduce from this kit alone (MATCH); about
half need inputs the kit cannot ship (full-resolution page images, the private workshop database, corpora
built from non-public mirrors); the rest need more time than this run allowed, or differ for documented
reasons (hash-seed dependence, fetched web pages that have changed). Every compared file of a MATCH round
agreed (most bit-exact).

| Verdict | Rounds |
|---|---|
| MATCH | 48 |
| DIFF | 8 |
| NEEDS-INPUT | 94 |
| NO-REFERENCE | 1 |
| ERROR | 1 |
| TIMEOUT | 17 |
| SKIPPED | 16 |
| **Total** | **185** |

| Round | Verdict | Files compared | Exact / within tol / differ | Not produced | Time (s) | Note |
|---|---|---|---|---|---|---|
| 1 | MATCH | 3 | 3 / 0 / 0 | 0 | 643.5 |  |
| 2 | MATCH | 3 | 3 / 0 / 0 | 0 | 78.4 |  |
| 3 | MATCH | 3 | 3 / 0 / 0 | 0 | 27.0 |  |
| 4 | MATCH | 7 | 7 / 0 / 0 | 0 | 342.6 |  |
| 5 | MATCH | 1 | 1 / 0 / 0 | 0 | 14.0 |  |
| 6 | MATCH | 1 | 1 / 0 / 0 | 0 | 12.7 |  |
| 7 | MATCH | 2 | 2 / 0 / 0 | 0 | 50.1 |  |
| 8 | MATCH | 2 | 2 / 0 / 0 | 0 | 159.0 |  |
| 9 | MATCH | 1 | 1 / 0 / 0 | 0 | 19.0 |  |
| 10 | MATCH | 3 | 3 / 0 / 0 | 0 | 2167.8 | Rebuilds the round-10 corpora from the fetched raw texts (make data), then validates. |
| 11 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 16 | 1.6 | missing input not in the kit: data11/corpora/it_isdt.json.gz (listed in kit_tools/inputs.tsv: build:python3 scripts11/01_build_ud.py) |
| 12 | NEEDS-INPUT | 1 | 0 / 0 / 1 | 6 | 309.3 | commands from scripts12/run_all.sh; missing input not in the kit: scripts12/segment_rs/target/release/segment_rs |
| 13 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | no runnable numbered scripts |
| 14 | TIMEOUT | 9 | 8 / 0 / 1 | 1 | 10800.4 | partial outputs at the time limit differ from the complete committed files; order from REPORT14 (Reproduce); 148 applies only to results produced before the layout fix; timeout after 10800 s in: python3 scripts14/146_key_indicator.py |
| 15 | TIMEOUT | 9 | 3 / 0 / 6 | 2 | 10800.0 | partial outputs at the time limit differ from the complete committed files; fetches the world corpora from the web (some sources rate-limit or have moved, which can change short corpora); timeout after 10800 s in: python3 scripts15/155_bootstrap.py |
| 15b | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: data15/corpora/; world corpora built by scripts15/150_fetch.py + 151_build.py |
| 15c | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: data15/corpora/; world corpora built by scripts15/150_fetch.py + 151_build.py |
| 15d | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: data15/corpora/; world corpora built by scripts15/150_fetch.py + 151_build.py |
| 16 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/; full-resolution Beinecke page images, not shipped |
| 17 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/; full-resolution Beinecke page images, not shipped |
| 18 | DIFF | 1 | 0 / 0 / 1 | 0 | 250.3 | Monte Carlo draw order depends on the Python string hash seed (a set of strings feeds one random generator in 180_label_tests.py); observed counts are identical and null statistics agree to about 1%, z-scores shift by ... |
| 19 | MATCH | 6 | 6 / 0 / 0 | 5 | 913.3 |  |
| 20 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 3 | 1.1 | missing input not in the kit: data20/raw/lit_sanctorum.txt (listed in kit_tools/inputs.tsv: mirror) |
| 21 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 11 | 2.9 | missing input not in the kit: results21/page_sets.json |
| 22 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 9 | 29.3 | missing input not in the kit: data15/raw/americas_scans/ollanta_1875/qc/prep0114_0.png |
| 23 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | needs the Latin PROIEL treebank corpus (data11/corpora/la_proiel.json.gz, mirror-only input) and the external VADUGWI reference implementation (vendor/, not included) |
| 24 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 3.3 | missing input not in the kit: results22/work/voynich_manifest.json |
| 25 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 9 | 303.6 | missing input not in the kit: data15/corpora/latin_bede.json (listed in kit_tools/inputs.tsv: build:python3 scripts15/150_fetch.py && python3 scripts15/151_build.py) |
| 26 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | needs inputs the kit cannot ship: 260 reads the private workshop database, 261 reads full-resolution page images from a local image library (fetchable from the Beinecke IIIF service, no fetch script yet), and 262 ... |
| 27 | MATCH | 1 | 1 / 0 / 0 | 0 | 175.3 |  |
| 28 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 11 | 162.2 | missing input not in the kit: results17/cache/dark/f10r.npz (listed in kit_tools/inputs.tsv: build:python3 scripts17/171_measure.py) |
| 29 | MATCH | 2 | 1 / 1 / 0 | 0 | 2331.6 |  |
| 32 | DIFF | 8 | 7 / 0 / 1 | 2 | 104.8 | downloads scans from archive.org and fonts at run time (needs network); compares data32 index JSON only; exit != 0: python3 scripts32/322_masons_build.py (see .reproduce/32/log_02.txt) |
| 33 | NEEDS-INPUT | 1 | 1 / 0 / 0 | 4 | 1.8 | missing input not in the kit: results17/cache/dark/f44v.npz (listed in kit_tools/inputs.tsv: build:python3 scripts17/171_measure.py) |
| 34 | MATCH | 5 | 5 / 0 / 0 | 0 | 1141.0 |  |
| 35 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/; 350 and 352 to 355 need the full-resolution page images |
| 36 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 8 | 38.0 | missing input not in the kit: data20/genres20.json (listed in kit_tools/inputs.tsv: build:python3 scripts20/10_build_genres.py) |
| 37 | MATCH | 4 | 3 / 1 / 0 | 0 | 3859.5 |  |
| 38 | MATCH | 7 | 7 / 0 / 0 | 0 | 231.6 |  |
| 39 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 7 | 4.4 | missing input not in the kit: results39/f57v_quadrants_marks.json |
| 40 | TIMEOUT | 1 | 1 / 0 / 0 | 1 | 5400.2 | 401_labels.py runs 620k single-threaded permutation statistics (about 2-3 h idle); did not finish within 5400 s |
| 41 | MATCH | 5 | 5 / 0 / 0 | 0 | 344.6 | 410 and 411 build the eye-labelling sheets; the labels are committed |
| 42 | NEEDS-INPUT | 7 | 6 / 0 / 1 | 5 | 824.6 | Known non-reproducible in part: 421_seriation.py permutes sections in the order of a Python set of strings ('for s in set(secs.tolist())') with one shared random generator, so the permutation p-values in ... |
| 43 | MATCH | 5 | 5 / 0 / 0 | 0 | 1785.7 |  |
| 44 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 6 | 10.8 | missing input not in the kit: data15/corpora/hebrew_biblical.json (listed in kit_tools/inputs.tsv: build:python3 scripts15/150_fetch.py && python3 scripts15/151_build.py) |
| 44b | NEEDS-INPUT | 0 | 0 / 0 / 0 | 4 | 11.3 | missing input not in the kit: data15/corpora/nahuatl_guerrero_nt.json (listed in kit_tools/inputs.tsv: build:python3 scripts15/150_fetch.py && python3 scripts15/151_build.py) |
| 45 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 12 | 13.1 | missing input not in the kit: python module pytesseract |
| 46 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 18 | 4.8 | missing input not in the kit: results17/cache/dark/f2v.npz (listed in kit_tools/inputs.tsv: build:python3 scripts17/171_measure.py) |
| 47 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 5 | 58.4 | missing input not in the kit: results22/work/voynich_manifest.json |
| 48 | NEEDS-INPUT | 1 | 0 / 0 / 1 | 5 | 5.2 | missing input not in the kit: library/manuscripts/voynich/source/0162-88v-and-89r.jpg |
| 49 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 5 | 2.4 | missing input not in the kit: data15/corpora/latin_bede.json (listed in kit_tools/inputs.tsv: build:python3 scripts15/150_fetch.py && python3 scripts15/151_build.py) |
| 50 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 3 | 1.9 | missing input not in the kit: data20/genres20.json (listed in kit_tools/inputs.tsv: build:python3 scripts20/10_build_genres.py) |
| 51 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 6 | 281.4 | missing input not in the kit: ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/data/meaningful/texts/Historical - Portuguese - Technical - Coloquios dos simples.txt ... |
| 52 | NEEDS-INPUT | 1 | 0 / 0 / 1 | 1 | 4008.4 | missing input not in the kit: data20/raw/psalms_index.txt (listed in kit_tools/inputs.tsv: mirror) |
| 53 | MATCH | 6 | 0 / 6 / 0 | 0 | 3474.5 |  |
| 54 | MATCH | 4 | 0 / 4 / 0 | 0 | 3236.8 |  |
| 55 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/; full-resolution Beinecke page images, not shipped |
| 56 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | by-eye object catalogue: 561 needs the full-resolution page images and the private workshop database, 560 is an interactive viewer, 562 pushes to a local workshop; results56 holds only PNG contact sheets |
| 57 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 6 | 0.3 | missing input not in the kit: data31/merchant_marks/index.json |
| 58 | TIMEOUT | 3 | 0 / 0 / 3 | 1 | 5400.4 | partial outputs at the time limit differ from the complete committed files; timeout after 5400 s in: python3 scripts58/582_run.py |
| 59 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 8 | 22.6 | missing input not in the kit: results59/counts_raterA.json |
| 60 | NEEDS-INPUT | 1 | 1 / 0 / 0 | 10 | 20.8 | missing input not in the kit: results60/labels_pass1.txt |
| 61 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 8 | 3.2 | missing input not in the kit: results17/cache/dark/f10r.npz (listed in kit_tools/inputs.tsv: build:python3 scripts17/171_measure.py) |
| 61b | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 5.0 | missing input not in the kit: results61/remainders.npz |
| 61c | NEEDS-INPUT | 0 | 0 / 0 / 0 | 6 | 4.0 | missing input not in the kit: results30/work/aligned.json |
| 61d | NEEDS-INPUT | 0 | 0 / 0 / 0 | 3 | 3.1 | missing input not in the kit: results17/cache/dark/f21r.npz (listed in kit_tools/inputs.tsv: build:python3 scripts17/171_measure.py) |
| 62 | MATCH | 5 | 5 / 0 / 0 | 0 | 2305.1 |  |
| 63 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 0.4 | missing input not in the kit: data63/raw/tcp/A21347.xml (listed in kit_tools/inputs.tsv: mirror) |
| 64 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 10 | 0.2 | missing input not in the kit: library/manuscripts/voynich/source/0127-70v-part.jpg |
| 65 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 6 | 0.6 | missing input not in the kit: library/manuscripts/voynich/source/0158-85v-and-86r-foldout.jpg |
| 66 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/; full-resolution page images and the private workshop database (663), not shipped |
| 67 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 8 | 1.1 | missing input not in the kit: library/manuscripts/voynich/source/0135-f75r.jpg |
| 68 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 1 | 0.3 | missing input not in the kit: data26/prior_research_by_page.json |
| 69 | TIMEOUT | 5 | 4 / 0 / 1 | 2 | 10800.2 | partial outputs at the time limit differ from the complete committed files; 690, 691, 692 and 694 need the full-resolution page images (not shipped); 693 and 695 are re-run from the committed group and assignment files; timeout after 10800 s in: python3 scripts69/693_tests.py |
| 70 | NEEDS-INPUT | 1 | 1 / 0 / 0 | 3 | 322.6 | missing input not in the kit: ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/data/meaningful/texts/Historical - German - Technical - German Herbarium.txt (listed in ... |
| 71 | MATCH | 2 | 1 / 1 / 0 | 0 | 953.8 |  |
| 72 | NEEDS-INPUT | 1 | 1 / 0 / 0 | 2 | 1313.9 | missing input not in the kit: ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/data/meaningful/texts/Historical - German - Technical - German Herbarium.txt (listed in ... |
| 73 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | needs results22/work/voynich_manifest.json, an intermediate built from full page images that the kit does not ship |
| 74 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 4 | 415.0 | missing input not in the kit: data15/corpora/hebrew_biblical.json (listed in kit_tools/inputs.tsv: build:python3 scripts15/150_fetch.py && python3 scripts15/151_build.py) |
| 75 | MATCH | 1 | 1 / 0 / 0 | 0 | 439.6 |  |
| 76 | DIFF | 4 | 2 / 0 / 2 | 0 | 3184.7 | small differences (about 3e-4 relative) in the Italian d_first line-grammar setting (linegrammar.json, verdict.json); cause not confirmed (float or annealing-selection sensitivity); conclusions unchanged |
| 77 | TIMEOUT | 11 | 11 / 0 / 0 | 19 | 10800.3 | timeout after 10800 s in: python3 scripts77/772_controls.py |
| 78 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 12 | 1.0 | missing input not in the kit: library/manuscripts/voynich/source/0114-f57v.jpg |
| 79 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 3 | 0.7 | missing input not in the kit: data15/raw/round79/Unihan.zip |
| 80 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 5 | 12.5 | missing input not in the kit: data79/lines/tang_pinyin.json (listed in kit_tools/inputs.tsv: mirror) |
| 81 | MATCH | 1 | 1 / 0 / 0 | 0 | 119.6 |  |
| 82 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 3 | 24.8 | missing input not in the kit: data79/lines/tang_pinyin.json (listed in kit_tools/inputs.tsv: mirror) |
| 83 | TIMEOUT | 2 | 0 / 0 / 2 | 3 | 5400.1 | partial outputs at the time limit differ from the complete committed files; timeout after 5400 s in: python3 scripts83/832_search.py |
| 84 | MATCH | 1 | 1 / 0 / 0 | 0 | 540.3 |  |
| 85 | MATCH | 3 | 3 / 0 / 0 | 1 | 2475.0 |  |
| 86 | NEEDS-INPUT | 1 | 1 / 0 / 0 | 6 | 432.6 | missing input not in the kit: ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/data/meaningful/texts/Historical - German - Technical - German Herbarium.txt (listed in ... |
| 87 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 6 | 0.5 | missing input not in the kit: results22/work/voynich_manifest.json |
| 88 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 6 | 14.7 | missing input not in the kit: ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/data/meaningful/texts/Historical - German - Technical - German Herbarium.txt (listed in ... |
| 89 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | no runnable numbered scripts |
| 90 | TIMEOUT | 1 | 1 / 0 / 0 | 4 | 10801.4 | 902 and 903 need page images (not shipped); 900 is run with the frozen parameters; timeout after 10800 s in: python3 scripts90/901_validate.py |
| 91 | TIMEOUT | 22 | 22 / 0 / 0 | 14 | 10801.4 | timeout after 10800 s in: python3 scripts91/911_run.py voynich |
| 92 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 8 | 1.4 | missing input not in the kit: results30/work/aligned.json |
| 93 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: data63/units63.json; 930, 931, 933 and 939 need the page images (their outputs are seeded); 938 needs data63/units63.json, built from mirror-only inputs |
| 94 | MATCH | 26 | 26 / 0 / 0 | 0 | 1315.2 | the natural-text closer step (941_run.py natural) needs data63/units63.json (mirror-only); the committed natural_closers.json is used as given |
| 95 | NEEDS-INPUT | 3 | 1 / 0 / 2 | 26 | 106.0 | missing input not in the kit: results30/work/protos.npz |
| 96 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/; full-resolution page images, stroke traces built from them and cached deskew data, not shipped |
| 97 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 3 | 95.7 | missing input not in the kit: results17/cache/dark/f2v.npz (listed in kit_tools/inputs.tsv: build:python3 scripts17/171_measure.py) |
| 98 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 7 | 15.8 | missing input not in the kit: ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/data/meaningful/texts/Historical - German - Technical - German Herbarium.txt (listed in ... |
| 99 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 7 | 39.1 | missing input not in the kit: data32/symbollab_sets.json |
| 100 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 21 | 1.0 | missing input not in the kit: data31/merchant_marks/index.json |
| 101 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 | 0.2 | the source project never committed results for this round; missing input not in the kit: data32/symbollab_sets.json |
| 102 | MATCH | 2 | 1 / 1 / 0 | 13 | 4589.3 | 1021_inventories.py only (2 files compared, 1 exact, 1 within tolerance); 1022 to 1028 need glyph crops cut from the page images (not shipped) |
| 103 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/; full-resolution page images and the round-17 darkness cache built from them, not shipped |
| 104 | TIMEOUT | 60 | 60 / 0 / 0 | 52 | 5400.4 | timeout after 5400 s in: python3 scripts104/1041_grid.py dante |
| 105 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: results96/stroketrace/pages, library/manuscripts/voynich/source/; stroke traces of the page images and the CATMuS control fetch, not shipped |
| 106 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 7 | 17.8 | missing input not in the kit: data63/units63.json (listed in kit_tools/inputs.tsv: mirror) |
| 107 | TIMEOUT | 1 | 0 / 0 / 1 | 11 | 5400.9 | partial outputs at the time limit differ from the complete committed files; timeout after 5400 s in: python3 scripts107/1070_voynich_ref.py |
| 108 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 39 | 1.0 | missing input not in the kit: data108/line_zl_map.v1.json |
| 109 | TIMEOUT | 9 | 1 / 0 / 8 | 35 | 5400.1 | the full round takes about 14 h (pairs and mix); a reduced rerun was stopped when the run was wound down |
| 110 | NEEDS-INPUT | 1 | 1 / 0 / 0 | 9 | 2962.4 | missing input not in the kit: ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/data/meaningful/texts/Historical - German - Technical - German Herbarium.txt (listed in ... |
| 111 | TIMEOUT | 1 | 1 / 0 / 0 | 6 | 5401.9 | 1110 to 1112, 1114 to 1118 and 1119 need the page images and stroke traces (not shipped), or push to a local workshop; timeout after 5400 s in: python3 scripts111/1119b_s_hook_carving.py |
| 112 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 24 | 1.4 | missing input not in the kit: python module torch |
| 113 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 7 | 2.9 | missing input not in the kit: python module torch |
| 114 | NEEDS-INPUT | 14 | 13 / 0 / 1 | 2 | 426.6 | needs the brotli package (in requirements.txt) for WOFF2 output; missing input not in the kit: ... |
| 115 | MATCH | 1 | 1 / 0 / 0 | 8 | 407.8 | 1150 to 1152 need the page images and ink traces (not shipped); 1150 also fails on an entry of results95/font_v3/mapping.json without a 'glyph' key, which changed after round 115 ran |
| 116 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | needs full-resolution page images (a local image library built from the Beinecke IIIF service; no fetch script in the kit) |
| 117 | MATCH | 1 | 1 / 0 / 0 | 0 | 2091.2 |  |
| 118 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 1 | 98.5 | declared in rounds.json (not rerun after the declaration): library/manuscripts/voynich/source/; full-resolution page images and stroke traces built from them, not shipped |
| 119 | TIMEOUT | 0 | 0 / 0 / 0 | 1 | 5401.0 | timeout after 5400 s in: python3 scripts119/1191_r107v2_wave3_ac.py |
| 120 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/0121-f67r.jpg; full-resolution f67r page image, not shipped |
| 121 | MATCH | 2 | 2 / 0 / 0 | 0 | 348.7 |  |
| 122 | MATCH | 2 | 2 / 0 / 0 | 0 | 31.2 |  |
| 123 | MATCH | 2 | 2 / 0 / 0 | 0 | 380.1 |  |
| 124 | MATCH | 2 | 2 / 0 / 0 | 0 | 166.6 |  |
| 125 | DIFF | 2 | 0 / 0 / 2 | 0 | 258.3 | calibrated entropies and control z-scores differ by a few percent from the published run; cause not determined (draw-order or hash-seed dependence is the likeliest); not investigated further |
| 126 | MATCH | 2 | 2 / 0 / 0 | 0 | 697.8 |  |
| 127 | NO-REFERENCE | 0 | 0 / 0 / 0 | 0 | 1931.9 | the source project never committed results for this round |
| 128 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 22.2 | missing input not in the kit: data63/units63.json (listed in kit_tools/inputs.tsv: mirror) |
| 129 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 0.4 | missing input not in the kit: ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/data/meaningful/texts/Historical - Flemish - Technical - Cruydeboeck.txt (listed in ... |
| 130 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/; glyph crops cut from the full-resolution page images, not shipped |
| 131 | DIFF | 2 | 1 / 0 / 1 | 0 | 120.3 | null pools are built by iterating a Python set of strings (1311_controls_pilot.py) before random draws, so null means and z-scores depend on the unrecorded hash seed of the published run (differences about 1%); observed values match |
| 132 | MATCH | 2 | 2 / 0 / 0 | 0 | 86.4 |  |
| 133 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 12.3 | missing input not in the kit: var/r130/crops_r130.pkl |
| 134 | MATCH | 2 | 2 / 0 / 0 | 0 | 7343.7 | writes its results to results77b/ |
| 135 | MATCH | 2 | 2 / 0 / 0 | 0 | 1412.1 |  |
| 136 | NEEDS-INPUT | 1 | 1 / 0 / 0 | 1 | 189.6 | missing input not in the kit: python module fitz |
| 137 | NEEDS-INPUT | 1 | 1 / 0 / 0 | 1 | 357.7 | missing input not in the kit: library/manuscripts/voynich/source/0003-f1r.jpg |
| 138 | MATCH | 2 | 2 / 0 / 0 | 0 | 922.9 |  |
| 139 | MATCH | 2 | 2 / 0 / 0 | 0 | 10.3 |  |
| 140 | MATCH | 2 | 2 / 0 / 0 | 0 | 33.3 |  |
| 141 | MATCH | 1 | 1 / 0 / 0 | 1 | 14.9 | 1412 arm 3 needs the full-resolution sheet images (not shipped); the controls are re-run |
| 142 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 3.7 | missing input not in the kit: data11/raw/UD_English-EWT/en_ewt-ud-train.conllu (listed in kit_tools/inputs.tsv: mirror) |
| 143 | MATCH | 2 | 2 / 0 / 0 | 0 | 14.8 |  |
| 144 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 0.8 | missing input not in the kit: data15/corpora/korean_bible__syllable.json (listed in kit_tools/inputs.tsv: build:python3 scripts15/150_fetch.py && python3 scripts15/151_build.py) |
| 145 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 3.4 | missing input not in the kit: data11/raw/UD_Latin-PROIEL/la_proiel-ud-train.conllu (listed in kit_tools/inputs.tsv: mirror) |
| 146 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/0206-f116v.jpg; full-resolution f116v page image, not shipped |
| 147 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 3.5 | missing input not in the kit: library/manuscripts/voynich/source/0114-f57v.jpg |
| 148 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 4.5 | missing input not in the kit: data11/raw/UD_Latin-PROIEL/la_proiel-ud-train.conllu (listed in kit_tools/inputs.tsv: mirror) |
| 149 | MATCH | 2 | 2 / 0 / 0 | 0 | 1082.8 |  |
| 150 | MATCH | 2 | 2 / 0 / 0 | 0 | 3344.8 |  |
| 151 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 8.2 | missing input not in the kit: data11/raw/UD_Latin-PROIEL/la_proiel-ud-train.conllu (listed in kit_tools/inputs.tsv: mirror) |
| 152 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 1 | 182.5 | missing input not in the kit: var/r152/catmus_diplomatic_14_15c.jsonl |
| 153 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: var/r153/Zurich_Rh15_1375.jpg, var/r152/catmus_diplomatic_14_15c.jsonl; dated-hand page images and caches, not shipped |
| 154 | DIFF | 2 | 0 / 0 / 2 | 0 | 1951.9 | Known non-reproducible: the script uses Python's salted built-in hash(), so simulator values change from run to run (see research/REPORT172_SLOT_ORDER_HEAD_TO_HEAD.md, reproduction table; source issue #684). Run and ... |
| 155 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 3 | 3.8 | missing input not in the kit: library/manuscripts/voynich/source/0161-f88r.jpg |
| 156 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 2 | 1.1 | declared in rounds.json (not rerun after the declaration): data63/units63.json; genre-control units built from mirror-only inputs (see research/data63/SOURCES.md) |
| 157 | DIFF | 1 | 0 / 0 / 1 | 2 | 274.4 | Known non-reproducible: the script uses Python's salted built-in hash(), so simulator values change from run to run (see research/REPORT172_SLOT_ORDER_HEAD_TO_HEAD.md, reproduction table; source issue #684). Run and ... |
| 158 | MATCH | 2 | 2 / 0 / 0 | 0 | 749.9 |  |
| 159 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 3 | 0.7 | declared in rounds.json (not rerun after the declaration): data63/units63.json; genre-control units built from mirror-only inputs (see research/data63/SOURCES.md) |
| 160a | NEEDS-INPUT | 0 | 0 / 0 / 0 | 0 |  | missing input not in the kit: library/manuscripts/voynich/source/; full-resolution page images, not shipped |
| 160b | TIMEOUT | 0 | 0 / 0 / 0 | 2 | 5404.1 | timeout after 5400 s in: python3 scripts160b/1601_r102_calibration.py |
| 160c | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | needs the private workshop image library (library/manuscripts/voynich/r28/manifest.json and crops); the labels themselves are published in data/human_labels/R160c |
| 161 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 3 | 212.5 | declared in rounds.json (not rerun after the declaration): data63/units63.json; imports round 156, which needs data63/units63.json |
| 162 | MATCH | 4 | 4 / 0 / 0 | 0 | 5385.2 |  |
| 163 | TIMEOUT | 0 | 0 / 0 / 0 | 5 | 10801.7 | timeout after 10800 s in: python3 scripts163/1631_proposal_v.py controls |
| 164 | ERROR | 0 | 0 / 0 / 0 | 5 | 189.3 | fetches public texts (Gutenberg, archive.org, it.wikisource) at run time; needs network, and the fetched pages may have changed; exit != 0: python3 scripts164/1640_fetch_genre_corpora.py all (see ... |
| 165 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 5 | 62.2 | missing input not in the kit: data15/corpora/arabic_quran.json (listed in kit_tools/inputs.tsv: build:python3 scripts15/150_fetch.py && python3 scripts15/151_build.py) |
| 166 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 3 | 14.5 | missing input not in the kit: python module fitz |
| 167 | DIFF | 7 | 2 / 1 / 4 | 0 | 6633.5 | not yet investigated |
| 168 | TIMEOUT | 2 | 0 / 0 / 2 | 4 | 5400.8 | about 30 to 35 min on an idle machine; did not finish within 5400 s on the loaded machine; the rerun was stopped when the run was wound down |
| 171 | MATCH | 4 | 4 / 0 / 0 | 0 | 3848.9 |  |
| 172 | NEEDS-INPUT | 0 | 0 / 0 / 0 | 5 | 1.9 | declared in rounds.json (not rerun after the declaration): data63/units63.json; imports round 159, which needs data63/units63.json |
| aa | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | no runnable numbered scripts |
| ae | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | no runnable numbered scripts |
| ae2 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | no runnable numbered scripts |
| ae3 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | no runnable numbered scripts |
| ae4 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | no runnable numbered scripts |
| ae5 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | no runnable numbered scripts |
| ae6 | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | no runnable numbered scripts |
| z | SKIPPED | 0 | 0 / 0 / 0 | 0 |  | no runnable numbered scripts |

## Maintainer smoke run (inputs from a mirror)

This run used inputs copied from a maintainer mirror (hash-checked), not a clean clone; rows that are MATCH
here may need inputs a clean clone does not have. The clean-clone results are in the next section.

Run on 2026-11-28, Linux x86_64, 16 cores (shared with other jobs; load average up to 60 during the runs),
Python 3.14.6, numpy 2.4.4, kit commit of that day, source commit 8e4ac648e691. Inputs not shipped were
verified against `kit_tools/inputs.tsv` (Latin Library Bede pages and voynich.nu transliterations were
fetched from the web and matched the recorded sha256; the rest were copied from a maintainer mirror and
matched). Default tolerance: relative 1e-6.

| Round | Verdict | Files compared (exact / within tol / differ) | Not produced | Notes |
|---|---|---|---|---|
| 10 | MATCH | 3 (3 / 0 / 0) | 0 | Corpora rebuilt from the fetched raw texts, then validated (734 s). |
| 26 | SKIPPED | - | - | Needs the private workshop database, full-resolution page images and a data file withheld for privacy (rounds.json `skip`). A first run failed on the database as expected. |
| 49 | DIFF (incomplete) | 3 (1 / 0 / 2) | 2 | Hit the 1 h timeout in `491_search.py` on a loaded machine. `pc.json` differs (best key order 1,2 vs 2,1 on tied keys: 886 values); `search.jsonl` was cut short (60 of 66 lines). A rerun with a 3 h timeout was still running when this table was written. |
| 104 | not completed | - | - | `1041_grid.py` (the generator grid, 30 seeds per setting) was still running after the first step at the time of writing; an earlier attempt was stopped by the maintainer. |
| 117 | NO-REFERENCE | 0 | - | The script runs to completion (about 16 min); its committed result `results117/stroke_primitives117.json` is withheld for privacy, so there is nothing to compare in the kit. |
| 126 | MATCH | 2 (2 / 0 / 0) | 0 | |
| 154 | DIFF (known) | 2 (0 / 0 / 2) | 0 | Known non-reproducible (salted `hash()`); listed above. |
| 157 | DIFF (known) | 1 (0 / 0 / 1) | 2 | Known non-reproducible; in this run gate G4 failed, so the script refused the evaluation (as its prereg requires). |
| 159 | MATCH | 2 (2 / 0 / 0) | 1 | `smoke_159.json` is written only by a smoke option not used here. |
| 168 | DIFF (incomplete) | 2 (0 / 0 / 2) | 4 | Hit the 1 h timeout on a loaded machine; only partial `work/` checkpoints were compared (`splits_B` 240 of 400 rows; `splits_A` values differ, e.g. D_lang 20.94 vs 21.25 — not yet explained). A rerun with a 3 h timeout was still running when this table was written. |
| 171 | MATCH (mirror inputs) | 4 (4 / 0 / 0) | 0 | Needs bundled and mirror inputs; see the clean-clone section. |
| 172 | DIFF | 5 (3 / 0 / 2) | 0 | `eval_172a`, `diag_172`, `junction_172` exact; `controls_172` and `controls_172a` differ. The controls run the round-154 slot simulator, whose facets use the salted `hash()` (REPORT172, section on R154/R157a), so this is the same known issue. `1720` (re-running R154/R157a) is not run. |


## Clean-clone run

Run on 2026-11-28/29 from fresh clones of the published history (two clones in different directories),
Python 3.14.6 with `pip install -r requirements.txt`, inputs from `make data` only (no mirror), on a machine
shared with other jobs (load average 25 to 60). `make data` fetched the Bede pages and voynich.nu files
(sha256 identical to the published run), copied the bundled inputs, and rebuilt the corpora; the 25 raw
Wikisource pages now differ from the published copies (MediaWiki rendering changed), but the corpora built from
them are byte-identical to the published ones. The build scripts' rewrites of committed files were restored.

| Round | Verdict | Files compared (exact / within tol / differ) | Notes |
|---|---|---|---|
| 4 | MATCH | 7 (7 / 0 / 0) | Both clones (271 s and 332 s); the second clone sits in a different directory. |
| 23 | SKIPPED | - | Needs the PROIEL treebank corpus (mirror-only input) and the external VADUGWI implementation. |
| 29 | MATCH | 2 (1 / 1 / 0) | 2,302 s; one file agrees within the 1e-6 tolerance (largest relative difference 3.9e-12). |
| 42 | NEEDS-INPUT | 7 (6 / 0 / 1) | `adoption.json` differs (known hash-seed issue, see above); the third script then needs full page images. |
| 116 | SKIPPED | - | Needs full-resolution page images. |
| 160c | SKIPPED | - | Needs the private workshop image library; the labels are in `data/human_labels/R160c`. |
| 171 | MATCH | 4 (4 / 0 / 0) | 1,634 s; uses the bundled control-print and OCR inputs. |

The privacy scan (generic rules only, as a contributor without the private terms sees it), the image check
and the alignment check all passed in the second clone.

