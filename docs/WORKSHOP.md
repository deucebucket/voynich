# Viewing the manuscript with the Manuscript Workshop

A step-by-step guide to looking at the Voynich manuscript page by page next to this kit's
transcriptions and findings. The workshop is optional: nothing in the kit needs it to reproduce a
round.

## 1. What the workshop is, and why use it with this kit

The [Manuscript Workshop](https://github.com/deucebucket/manuscript-workshop) is a local viewer and
annotation tool for any manuscript published as a IIIF manifest or as a folder of page images. It runs
on your own computer (it listens on `127.0.0.1` only) and keeps its data in your own folders. It gives
you a deep-zoom page viewer, transcription layers shown beside the page, notes pinned to regions,
image filters, saved crops and side-by-side comparison, and a research view for findings.

The project owner used it to inspect pages and to place the human labels published in
[`data/human_labels/`](../data/human_labels/README.md). With this kit it lets you:

- Read the EVA transliterations the rounds were computed from beside the page images;
- See every graded ledger row as a finding in the workshop's research view, with the path of the round's
  files in this kit;
- Check a result by eye on the page it is about.

The workshop repository is kept separately and is to be made public on its own (it is not public yet).
Its release tag for the version used with this kit will be written here when it is.

## 2. Install and build the workshop

Follow the workshop's own [README](https://github.com/deucebucket/manuscript-workshop#readme) and
[getting-started guide](https://github.com/deucebucket/manuscript-workshop/blob/main/docs/getting-started.md);
this page does not repeat its internals. In short you need Rust (stable) and Node.js 20 or newer, then
from a clone of the workshop repository:

```sh
git clone https://github.com/deucebucket/manuscript-workshop
cd manuscript-workshop
cargo build --release -p ws-cli              # the `ws` command
(cd web && npm ci && npm run build)          # the web app
```

- **Linux:** the commands above work as they are.
- **macOS:** install the Xcode command line tools first (`xcode-select --install`).
- **Windows:** install Rust with the MSVC toolchain and Node.js, run the same commands in PowerShell, and
  use `target\release\ws.exe` wherever this guide says `target/release/ws`.

In the steps below, run `ws` from the workshop checkout, and write `<kit>` for the path of your clone of
this repository.

## 3. Add the Voynich manuscript (Beinecke MS 408)

The manuscript is published by Yale University Library. Its official IIIF Presentation 3 manifest is

```
https://collections.library.yale.edu/manifests/2002046
```

(label "Cipher manuscript", call number Beinecke MS 408, provider Yale University Library; 213 canvases).

**In the app:** start the workshop (`target/release/ws serve`), open the address it prints, press **Add**
(Ctrl+O), paste the manifest URL, check the title, pages and the licence and attribution the form shows, and
press **Start**. Set the slug to `ms408` if the form offers one (the later steps use that slug; otherwise
use the slug the workshop shows).

**On the command line** (the same import), then build the zoom tiles:

```sh
target/release/ws import-iiif --slug ms408 --manifest https://collections.library.yale.edu/manifests/2002046 --title "Beinecke MS 408"
target/release/ws tiles --slug ms408
```

The import downloads every page image once at full resolution from Yale's image service (a few GB; an
interrupted import resumes when you run the same command again) and records the manifest's rights
statement with each page.

**Attribution and licence.** Credit the images as "Beinecke Rare Book and Manuscript Library, Yale
University, MS 408". Yale makes images of public-domain works available under its open-access policy
(<https://guides.library.yale.edu/openaccess>); the manifest itself carries Yale's generic rights notice,
and Yale states it cannot confirm the status of individual images. Check those terms before you share
images or derived work. See also [`DATA_LICENSES.md`](../DATA_LICENSES.md).

## 4. Load the kit's transcriptions and findings

### 4a. Transcriptions (IVTFF, EVA)

The rounds use the Zandbergen-Landini EVA transliteration and, for robustness checks, other
transliterations from voynich.nu, all in IVTFF (locus-tagged) format. `make data` in this kit fetches them
into `research/ledger/sources/voynich_nu_transliterations/` and checks them against the recorded sha256:

| File | Transliteration |
|---|---|
| `ZL3b-n.txt` | Zandbergen-Landini, EVA (the main one the rounds use) |
| `RF1b-e.txt`, `CD2a-n.txt`, `FG2a-n.txt`, `GC2a-n.txt`, `IT2a-n.txt` | the other transliterations used in robustness rounds; voynich.nu describes each one (`index.html` in the same directory is its transliteration page) |

Run `make data` in `<kit>` once, then import with the workshop's IVTFF reader (check the matching with
`--dry-run` first):

```sh
target/release/ws import-text ms408 <kit>/research/ledger/sources/voynich_nu_transliterations/ZL3b-n.txt --layer eva-zl --format ivtff --dry-run
target/release/ws import-text ms408 <kit>/research/ledger/sources/voynich_nu_transliterations/ZL3b-n.txt --layer eva-zl --format ivtff
target/release/ws import-text ms408 <kit>/research/ledger/sources/voynich_nu_transliterations/RF1b-e.txt --layer eva-rf1b --format ivtff
```

IVTFF page names (`<f1r>`) are matched to the manifest's page labels (`1r`). About 177 of the 226 IVTFF
pages match by label; the fold-out panels (`f67r1`, `f68v3`, `f85r2` and so on) have no single canvas
of the same name in Yale's manifest and are listed as unmatched (see Troubleshooting).

The kit's `research/data/eva_lines.jsonl` and `eva_words.jsonl` (the round-1 corpus, from the same ZL
source) are line and word tables used by the scripts, not an import format; use the IVTFF files.

### 4b. Research findings

Each graded row of the evidence ledger (`research/docs/ledger/grades.tsv`, 204 rows) can be written into
the workshop as a manuscript-level finding: grade, null strength, the rationale, and where the round's
files are in this kit. This uses the workshop's agent API, which is off by default:

1. Set `agent_api = true` in the workshop config (`target/release/ws paths` shows where the config file
   is; see the workshop's `docs/configuration.md`).
2. Create a token: `target/release/ws agent add kit-loader`. It is printed once; save it in a file only
   you can read.
3. Start the workshop: `target/release/ws serve`.
4. From `<kit>`:

   ```sh
   python3 kit_tools/workshop_load.py --manuscript ms408 --dry-run
   python3 kit_tools/workshop_load.py --manuscript ms408 --token-file <file holding the token>
   ```

The loader talks only to the loopback agent listener (`http://127.0.0.1:8461` by default), uses the
standard library only, and can be re-run; it replaces the same keys (`kit-R1` to `kit-R<n>`) with a new
version.

### 4c. The traced fonts

The project's traced fonts ([`fonts/README.md`](../fonts/README.md)) can be loaded as the manuscript's font
pack, so text is drawn in the traced glyphs: add `--fonts` to the loader command above. It uploads the main
font as the default and the five per-scribe families as variants `hand1` to `hand5`.

### 4d. Overlays

The kit's overlay figures (for example stroke traces, gap maps and crop sheets in `research/results*/`)
are PNG images made from the Beinecke pages; open them next to the page in your image viewer, using the
round card for the round. The kit does not ship vector overlay layers in the workshop's overlay format;
the format and its `PUT .../pages/<page>/overlays/<layer>` route are described in the workshop's
`docs/http-api.md` if you want to make your own.

## 5. What you can do then

Open the address `ws serve` prints (`http://127.0.0.1:8460`) in a browser on the same computer.

- **Browse pages:** pick "Beinecke MS 408" in the library; zoom and pan with the wheel, pinch or drag.
- **Read the transcription next to the page:** open the text pane and choose the `eva-zl` (or another imported)
  layer; lines follow the IVTFF locators.
- **Use image filters and comparison:** the filters view and the compare view show one page through
  different filters or two pages side by side (filters must be configured; see the workshop docs).
- **Read the findings:** the research view (`#/m/ms408/research`) lists the loaded ledger rows; each
  names the round card (`rounds/R<key>/README.md` in this kit), which lists the round's
  preregistration, report, scripts and results and how to reproduce it (`python3 reproduce.py --round
  <key>`).
- **Make your own notes:** long-press (or the `+` button) on a page adds a note pinned to that point. Your
  notes stay in your own workshop data directory.

## 6. Troubleshooting

| Problem | What to do |
|---|---|
| `import-iiif` stops part-way or reports failed pages | Run the same command again; it downloads only missing or failed pages. Yale's image service can be slow or rate-limit large downloads. |
| `import-text` lists unmatched pages | Expected for the fold-out panels (`f67r1` ... `f86v6`) and a few pages whose canvas label differs; run with `--dry-run` to see the list. Those lines are not shown until matched. |
| `ledger/sources/voynich_nu_transliterations/ZL3b-n.txt` does not exist | Run `make data` in the kit first; `python3 kit_tools/inputs.py status` shows what is missing or differs from the published run. |
| `workshop_load.py` gets HTTP 401 or 403 | The agent API is off, or the token is wrong: set `agent_api = true`, restart `ws serve`, create a new token with `ws agent add`. |
| `workshop_load.py` gets HTTP 404 | The `--manuscript` slug does not match the one you imported (`ms408` in this guide). |
| Connection refused | `ws serve` is not running, or the agent listener uses another address (`agent_bind` in the config). |
| Page tiles are missing or blurry | Run `target/release/ws tiles --slug ms408` after every import. |
| The browser page is empty | Build the web app (`cd web && npm ci && npm run build`) and restart `ws serve`. |

The project's own workshop database (its notes and pins) is private and not published; the labels
that tests used are in [`data/human_labels/`](../data/human_labels/README.md).
