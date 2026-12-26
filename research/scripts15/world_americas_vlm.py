#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Re-OCR the old indigenous-Americas books with the local Bonsai 27B vision model and compare with tesseract.

Companion to scripts15/world_americas_ocr.py (tesseract).  It re-uses that module's page rendering, photo
flattening, column split, European-language line filter, CER method and corpus format, and only swaps the
recogniser.  Output conventions follow the OCR module:

  raw VLM text   data15/raw/americas_scans/<key>/vlm/pNNNN_cK.txt   (one file per page and column crop;
                 gitignored with the rest of data15/raw) plus pNNNN_cK.json (seconds, tiles, finish reasons)
  QC report      data15/americas_vlm_qc.json    (CER VLM vs tesseract per QC page, hallucination checks)
  corpora        data15/corpora/<name>_vlm.json (same flat word-list format, same latin_glottal units)
  manifest       data15/manifest15_americas.json (entries <name>_vlm with ocr_engine, ocr_cer, ocr_grade, usable)
  doc            data15/AMERICAS_SOURCES.md, section between americas-vlm markers (the tesseract section
                 between americas-ocr markers is left alone)

MODEL ACCESS: model bonsai-27b-ternary (non-thinking) on a local server, through the project's local client
(tools.bonsai, not included in the kit), one request at a time; when the client refuses, wait 60 s and retry.

Image handling: the tesseract module's prepared column crop (header/margin crop, photo flattening, column
split) is sent as an OpenAI image_url base64 PNG.  Crops taller than TILE_H pixels are cut into tiles at
whitespace rows (never mid-line), every tile has its longest side <= 1600 px.
Sampling: temperature 0.1, top_p 0.8, top_k 20, presence_penalty 0, max_tokens 4000.

CER: exactly the tesseract module's method (lowercase letters and single spaces, approximate-substring edit
distance against data15/americas_ocr_qc.json), applied after the SAME classify_page line filter, so the
two engines are scored on identical terms.

Hallucination checks per QC column crop (the VLM text is compared with the page image and with two
independent witnesses, the hand reference and the tesseract text of the same crop):
  geometry   text lines found in the crop by a row-ink projection and words by horizontal gaps; the VLM line
             and word counts are compared with them (ratio; excess lines beyond the geometry)
  support    a VLM line is SUPPORTED when it matches the reference + tesseract witness text with an edit rate
             <= SUPPORT_MAX; others are UNCORROBORATED (could be a correct line that both witnesses missed)
  invented   an unsupported line is INVENTED when it is fluent European-language text (the stop-word test of
             the OCR module: the model translated, modernised or filled in from memory), when it duplicates
             another line of the page (loop / copy), or when it is one of the lines beyond the geometric line
             count.  invented rate = invented lines / VLM lines.
Thresholds for a full run: CER <= 5 percent AND invented rate <= INVENTED_MAX.

Commands
    python3 scripts15/world_americas_vlm.py qc [key ...]            VLM on the QC sample pages, CER, hallucination report
    python3 scripts15/world_americas_vlm.py run <key> [--pages a,b,c | --limit N]
    python3 scripts15/world_americas_vlm.py build                   corpora + manifest + doc for every source with VLM pages
    python3 scripts15/world_americas_vlm.py status                  pages done, seconds per page

NOTE: world_americas.py build and world_americas_ocr.py build rewrite parts of manifest15_americas.json
and AMERICAS_SOURCES.md; run this script's `build` last.
"""
import base64
import io
import json
import pathlib
import re
import sys
import time

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import world_americas_ocr as O  # noqa: E402
import world_americas as WA  # noqa: E402
import numpy as np  # noqa: E402
from tools.bonsai.client import chat, GpuBusy  # noqa: E402
from tools.bonsai.guard import MODEL, ROUTER  # noqa: E402

assert ROUTER == require("router_url") and MODEL == "bonsai-27b-ternary"
SCANS, CORP, MANIFEST, SOURCES_DOC, QC_FILE = O.SCANS, O.CORP, O.MANIFEST, O.SOURCES_DOC, O.QC_FILE
VLM_QC = O.DATA / "americas_vlm_qc.json"
MARK_B, MARK_E = "<!-- americas-vlm:begin -->", "<!-- americas-vlm:end -->"
ENGINE = "bonsai-27b-ternary (Ternary-Bonsai-2-27B GGUF, non-thinking, local vision model)"
CER_MAX = O.CER_MAX
INVENTED_MAX = 0.02          # invented-line rate allowed for a full run
SUPPORT_MAX = 0.35           # edit rate (per char) for a line to count as corroborated
TILE_H, MAX_SIDE = 1500, 1600
PARAMS = {"temperature": 0.1, "top_p": 0.8, "top_k": 20, "min_p": 0.0, "presence_penalty": 0.0}
PARAMS_NOTE = "presence_penalty 0 as specified; a tile that hits max_tokens or loops is retried ONCE with presence_penalty 1.5"
MAX_TOKENS = 4000
PROMPT = ("Transcribe EXACTLY the text in the image, in the original orthography, line by line. "
          "Do not translate, do not modernise the spelling, no commentary. "
          "Mark each unreadable character with ?. Output only the transcription, one output line per printed line.")
SEP = "\n=====COL=====\n"
# Second attempt (coordinator request): long-s / abbreviation instruction in the prompt and the per-page gutter
# split instead of the tesseract module's column split.  Output goes to <key>/vlm_v2/ so attempt 1 stays intact.
V2 = {"doctrina_1584", "tercero_1585"}
GUTTER = {k: True for k in V2}
PROMPT_V2_EXTRA = (" The book uses the long s (looks like f without the crossbar); transcribe it as s. "
                   "Expand no abbreviations; keep tildes as written.")


# ------------------------------------------------------------------ images
def png_b64(im):
    b = io.BytesIO()
    im.convert("L").save(b, format="PNG", optimize=False)
    return base64.b64encode(b.getvalue()).decode()


V2_SCALE = 1.6      # attempt 2: enlarge the crop (the long s / l / f confusion is a glyph-size problem) before tiling


def tile_image(im, scale=1.0):
    """Cut a prepared crop into tiles of at most TILE_H pixels height, at the emptiest row near each cut, and
    scale so the longest side is <= MAX_SIDE.  Returns a list of PIL images."""
    from PIL import Image
    if scale != 1.0:
        im = im.resize((int(im.size[0] * scale), int(im.size[1] * scale)), Image.LANCZOS)
    w, h = im.size
    if w > MAX_SIDE:
        im = im.resize((MAX_SIDE, int(h * MAX_SIDE / w)), Image.LANCZOS)
        w, h = im.size
    if h <= MAX_SIDE:
        return [im]
    ink = (np.array(im) < 140).sum(axis=1).astype(float)
    ink = np.convolve(ink, np.ones(5) / 5, mode="same")
    cuts, y = [0], 0
    while h - y > TILE_H:
        lo, hi = y + int(TILE_H * 0.7), y + TILE_H
        c = lo + int(np.argmin(ink[lo:hi]))
        cuts.append(c)
        y = c
    cuts.append(h)
    return [im.crop((0, a, w, b)) for a, b in zip(cuts, cuts[1:])]


# ------------------------------------------------------------------ per-page gutter detection (second attempt)
def _runs(mask):
    out, r0 = [], None
    for i, v in enumerate(list(mask) + [False]):
        if v and r0 is None:
            r0 = i
        if not v and r0 is not None:
            out.append((r0, i))
            r0 = None
    return out


def _fit(ys, xs, tol=45):
    """Robust line x = a*y + b: Theil-Sen start (median of pairwise slopes), then least squares on the inliers
    (residual <= tol px); the slope is limited to +-0.04 (a page photographed 2 degrees off axis)."""
    ys, xs = np.asarray(ys, float), np.asarray(xs, float)
    sl = [(xs[j] - xs[i]) / (ys[j] - ys[i]) for i in range(len(ys)) for j in range(i + 1, len(ys)) if abs(ys[j] - ys[i]) > 200]
    a0 = float(np.clip(np.median(sl), -0.04, 0.04)) if sl else 0.0
    co = np.array([a0, float(np.median(xs - a0 * ys))])
    for _ in range(3):
        keep = np.abs(np.polyval(co, ys) - xs) <= tol
        if keep.sum() >= 5:
            c2 = np.polyfit(ys[keep], xs[keep], 1)
            if abs(c2[0]) <= 0.04:
                co = c2
    return co


def gutter_split(im):
    """Split a flattened two-column page at the gutter found on THIS page (no fixed fractions) and drop the
    full-width block above the columns (Spanish text, headings).

      1. text lines by a row-ink projection (dark binding bars excluded);
      2. a first guess of the gutter x: the widest run of x, with dense text on both sides, that is blank in most
         lines;
      3. the cut is a straight, possibly tilted line x = x0 + k*(y - h/2) (photographed pages are rotated a
         little).  Every (x0, k) with k in +-0.04 and x0 within 5 percent of the guess is scored by the number of
         lines that are blank on the cut (5 px wide); full-width lines vote for no cut, column lines for the
         right one; the plateau of best-scoring (x0, k) is averaged;
      3b. the columns start at the first run of 4 consecutive lines that are blank on the cut, extended upward over
         oversized bands (drop capitals) that are blank on the cut too;
      4. left/right crops are cut row by row along the cut, the other side is filled white.
    Returns (crops, info); crops is [im] and info['ok'] False when the page has no two-column block."""
    from PIL import Image
    a = np.array(im.convert("L")) < 140
    h, w = a.shape
    valid = a.mean(axis=0) < 0.35                    # drop the dark binding / page-edge bars left by the flattening
    a = a & valid[None, :]
    body = np.convolve(a.sum(axis=1).astype(float), np.ones(3) / 3, mode="same")
    on = (body > max(3.0, 0.2 * np.percentile(body, 95))) & (body < 0.7 * valid.sum())
    all_bands = [b for b in _runs(on) if b[1] - b[0] >= 8]
    if len(all_bands) < 6:
        return [im], {"ok": False, "why": "too few lines"}
    med = float(np.median([b[1] - b[0] for b in all_bands]))
    bands = [b for b in all_bands if 0.5 * med <= b[1] - b[0] <= 2.2 * med]      # drop specks and merged blobs
    lo, hi = int(w * 0.30), int(w * 0.78)
    cs = np.concatenate([[0], np.cumsum(a.sum(axis=0).astype(float))])
    win = int(0.22 * w)
    xs_all = np.arange(lo, hi)
    L = cs[xs_all] - cs[np.maximum(xs_all - win, 0)]
    R = cs[np.minimum(xs_all + win, w)] - cs[xs_all]
    inside = (L >= 0.5 * L.max()) & (R >= 0.5 * R.max()) & valid[lo:hi]      # dense text on BOTH sides
    def blank_rows(bs):
        out = np.zeros((len(bs), hi - lo), dtype=bool)
        for i, (y0_, y1_) in enumerate(bs):
            ink = a[y0_:y1_, lo:hi].sum(axis=0) > 0
            out[i] = ~np.convolve(ink.astype(float), np.ones(5), mode="same").astype(bool)   # blank over 5 px
        return out
    blank = blank_rows(bands)
    cnt = (blank & inside[None, :]).sum(axis=0).astype(float)
    if cnt.max() < 0.4 * len(bands):
        return [im], {"ok": False, "why": "no gutter"}
    best = max(_runs(cnt >= 0.85 * cnt.max()), key=lambda r: r[1] - r[0])
    gw = best[1] - best[0]
    gx = lo + (best[0] + best[1]) // 2
    tol = int(0.05 * w)
    yb = np.array([(b[0] + b[1]) / 2 - h / 2 for b in bands])
    ks = np.arange(-0.04, 0.0401, 0.004)
    offs = np.arange(max(gx - tol, lo + 3), min(gx + tol, hi - 3) + 1, 3)
    score = np.zeros((len(ks), len(offs)))
    for ki, k in enumerate(ks):
        for oi, o in enumerate(offs):
            xi = np.clip((o + k * yb).astype(int) - lo, 0, hi - lo - 1)
            score[ki, oi] = blank[np.arange(len(bands)), xi].sum()
    top = score >= score.max() - 1
    kk, oo = np.where(top)
    k_best, o_best = float(ks[kk].mean()), float(offs[oo].mean())
    cut = lambda y_: o_best + k_best * (np.asarray(y_, float) - h / 2)
    col_like = blank[np.arange(len(bands)), np.clip((o_best + k_best * yb).astype(int) - lo, 0, hi - lo - 1)]
    start = None
    for i in range(len(bands) - 3):
        if col_like[i:i + 4].all():
            start = i
            break
    if start is None or score.max() < 0.4 * len(bands):
        return [im], {"ok": False, "why": "no two-column block", "score": float(score.max()), "lines": len(bands)}
    y_first = bands[start][0]
    for (y0_, y1_) in reversed([b for b in all_bands if b[1] <= y_first]):          # drop capitals above the first run
        cx = int(cut((y0_ + y1_) / 2))
        if (y1_ - y0_ > 2.2 * med or True) and a[y0_:y1_, max(cx - 2, 0):cx + 3].sum() <= 0.03 * (y1_ - y0_) * 5 and y_first - y1_ < 3 * med:
            y_first = y0_
        else:
            break
    y0 = max(0, y_first - 12)
    gy = np.clip(cut(np.arange(h)), lo, hi).astype(int)
    arr = np.array(im.convert("L"))
    whitened = 0
    for (y0_, y1_) in all_bands:                       # full-width lines inside the block (mid-page headings, drop capitals
        if y0_ < y_first:                              # spanning the gutter) would be cut in half: blank them out
            continue
        cx = int(cut((y0_ + y1_) / 2))
        ink_cut = a[y0_:y1_, max(cx - 2, 0):cx + 3].sum() > 0.12 * (y1_ - y0_) * 5
        both = a[y0_:y1_, max(cx - 80, 0):cx - 8].sum() > 0 and a[y0_:y1_, cx + 8:cx + 80].sum() > 0
        if ink_cut and both:
            arr[max(y0_ - 2, 0):y1_ + 2, :] = 255
            whitened += 1
    cols_ = np.arange(w)[None, :]
    left = np.where(cols_ < gy[:, None], arr, 255).astype("uint8")[y0:, :int(gy.max())]
    right = np.where(cols_ >= gy[:, None], arr, 255).astype("uint8")[y0:, int(gy.min()):]
    info = {"ok": True, "gutter_x": int(gx), "gutter_w": int(gw), "width": int(w), "y_start": int(y0), "lines": len(bands),
            "cut_score": float(score.max()), "lines_blank_on_cut_below_start": int(col_like[start:].sum()),
            "lines_below_start": len(bands) - start, "slope_px_per_1000px": round(k_best * 1000, 1),
            "x_top": int(gy[y0]), "x_bottom": int(gy[-1]), "full_width_lines_blanked": whitened}
    return [Image.fromarray(left), Image.fromarray(right)], info


def column_crops(key, page):
    """The prepared crops of one scan page: the tesseract module's, or (source flag 'gutter') the per-page
    gutter split.  Returns a list of PIL images."""
    s = O.BY_KEY[key]
    d = O.src_dir(s)
    tmp = d / "tmp"
    tmp.mkdir(exist_ok=True)
    png = O.render(d / "scan.pdf", page, tmp / f"v{page:04d}", s.get("dpi", O.DPI))
    try:
        if GUTTER.get(key):
            crops, _ = gutter_split(O.prep(png, {**s, "split": False})[0])
            return crops
        return O.prep(png, s)
    finally:
        png.unlink(missing_ok=True)



# ------------------------------------------------------------------ model call
def call_tile(im, task, v2=False, params=None):
    """One request for one tile.  Waits 60 s and retries while the GPU guard refuses."""
    content = [{"type": "text", "text": PROMPT + (PROMPT_V2_EXTRA if v2 else "")},
               {"type": "image_url", "image_url": {"url": "data:image/png;base64," + png_b64(im)}}]
    while True:
        try:
            r = chat([{"role": "user", "content": content}], profile="vlm-ocr", max_tokens=MAX_TOKENS,
                     task=task, params=params or PARAMS)
            return r
        except GpuBusy as e:
            print(f"    GPU guard refused ({e}); waiting 60 s", flush=True)
            time.sleep(60)
        except OSError as e:
            print(f"    request error {e}; waiting 60 s", flush=True)
            time.sleep(60)


def vdir_name(key):
    return "vlm_v2" if key in V2 else "vlm"


def vlm_dir(key):
    d = SCANS / key / vdir_name(key)
    d.mkdir(parents=True, exist_ok=True)
    return d


def clean_vlm(txt):
    """Strip markdown fences and blank lines the model may add around a transcription."""
    txt = re.sub(r"^```\w*\s*$", "", txt, flags=re.M)
    # lines made only of ?, punctuation and spaces are a runaway (the loop detector ignores punctuation-only tokens)
    return "\n".join(ln.rstrip() for ln in txt.splitlines() if ln.strip() and re.search(r"[^\W_]", ln))


def vlm_page(key, page, col, force=False):
    """VLM transcription of one column crop of one scan page (cached).  Returns (text, meta)."""
    d = vlm_dir(key)
    f, fm = d / f"p{page:04d}_c{col}.txt", d / f"p{page:04d}_c{col}.json"
    if f.exists() and fm.exists() and not force:
        return f.read_text(encoding="utf-8"), json.loads(fm.read_text())
    crops = column_crops(key, page)
    meta = {"page": page, "col": col, "ncols": len(crops), "tiles": 0, "secs": 0.0, "looped": 0,
            "finish": [], "tile_secs": [], "words_out": 0}
    if col >= len(crops):
        f.write_text("", encoding="utf-8")
        fm.write_text(json.dumps(meta))
        return "", meta
    parts = []
    for i, t in enumerate(tile_image(crops[col], V2_SCALE if key in V2 else 1.0)):
        t0 = time.time()
        r = call_tile(t, f"americas-vlm {key} p{page} c{col} t{i}", key in V2)
        if r["finish"] == "length" or r["looped"]:       # runaway repetition (seen once: 1,344 lines for a 16-line tile):
            meta["retried"] = meta.get("retried", 0) + 1  # retry once with the vendor presence penalty, log it
            r = call_tile(t, f"americas-vlm {key} p{page} c{col} t{i} retry", key in V2, {**PARAMS, "presence_penalty": 1.5})
        dt = time.time() - t0
        meta["tiles"] += 1
        meta["secs"] += dt
        meta["tile_secs"].append(round(dt, 1))
        meta["looped"] += int(bool(r["looped"]))
        meta["finish"].append(r["finish"])
        parts.append(clean_vlm(r["text"]))
    txt = "\n".join(p for p in parts if p)
    meta["secs"] = round(meta["secs"], 1)
    meta["words_out"] = len(txt.split())
    f.write_text(txt, encoding="utf-8")
    fm.write_text(json.dumps(meta))
    return txt, meta


# ------------------------------------------------------------------ geometry and support checks
def geometry(im):
    """(text lines, words) found in the crop by ink projection: rows of ink = lines, horizontal gaps wider than
    a third of the median line height inside a line = word breaks.  Crude on purpose; used as a ratio."""
    a = np.array(im.convert("L")) < 140
    a = a & (a.mean(axis=0) < 0.35)[None, :]            # ignore dark binding bars
    prof = np.convolve(a.sum(axis=1).astype(float), np.ones(3) / 3, mode="same")
    on = prof > max(2.0, 0.08 * prof.max())
    bands, r0 = [], None
    for i, v in enumerate(list(on) + [False]):
        if v and r0 is None:
            r0 = i
        if not v and r0 is not None:
            bands.append((r0, i))
            r0 = None
    bands = [b for b in bands if b[1] - b[0] >= 6]
    if not bands:
        return 0, 0
    med = float(np.median([b[1] - b[0] for b in bands]))
    bands = [b for b in bands if b[1] - b[0] >= 0.5 * med]          # drop specks and hairlines
    words = 0
    for r0, r1 in bands:
        cp = a[r0:r1].sum(axis=0) > 0
        gap, inword = 0, False
        for v in cp:
            if v:
                if not inword:
                    words += 1
                    inword = True
                gap = 0
            else:
                gap += 1
                if gap > max(4, 0.33 * med):
                    inword = False
    return len(bands), words


def line_dist_rate(line, witness):
    if not line:
        return 1.0
    return O.approx_substring_dist(line, witness) / len(line)


def hallucination(vlm_text, witness_text, stops, geom, s=None):
    """Per-crop invented-content report for the VLM text (all lines, unfiltered)."""
    lines = [ln.strip() for ln in vlm_text.splitlines() if ln.strip()]
    n_total, foot = len(lines), 0
    if s and s.get("foot_marker"):          # footnote block (real European text in the image, dropped by the pipeline)
        for i, ln in enumerate(lines):
            if re.match(s.get("foot_re") or O.FOOT, ln):
                foot = len(lines) - i
                lines = lines[:i]
                break
    wit = O.norm_cmp(witness_text)
    seen, rows = {}, []
    for ln in lines:
        n = O.norm_cmp(ln)
        if len(n) < 3:
            rows.append({"line": ln, "support": None, "kind": "empty"})
            continue
        segs = [O.norm_cmp(x) for x in re.split(r"\s\|\s", ln)]       # two-column footnote lines come out as 'a | b'
        segs = [x for x in segs if len(x) >= 3]
        rate = line_dist_rate(n, wit)
        if len(segs) > 1:
            rate = min(rate, max(line_dist_rate(x, wit) for x in segs))
        rows.append({"line": ln, "support": round(rate, 3), "norm": n})
        seen[n] = seen.get(n, 0) + 1
    gl, gw = geom
    excess = max(0, n_total - gl) if gl else 0
    out = []
    for idx, r in enumerate(rows):
        if r.get("kind") == "empty":
            continue
        sup = r["support"] <= SUPPORT_MAX
        why = None
        if not sup:
            if O.line_foreign(r["line"], stops):
                why = "european-language text"
            elif seen[r["norm"]] > 1:
                why = "duplicate of another line"
        r["supported"], r["invented_reason"] = sup, why
        out.append(r)
    # lines beyond the geometric count: the last `excess` unsupported lines count as invented
    if excess:
        unsup = [r for r in out if not r["supported"] and not r["invented_reason"]]
        for r in unsup[-excess:]:
            r["invented_reason"] = "beyond geometric line count"
    n = len(out)
    inv = [r for r in out if r["invented_reason"]]
    return {"vlm_lines": n, "footnote_lines_excluded": foot, "vlm_lines_total": n_total, "geom_lines": gl, "geom_words": gw, "vlm_words": len(vlm_text.split()),
            "line_ratio": round(n_total / gl, 3) if gl else None,
            "word_ratio": round(len(vlm_text.split()) / gw, 3) if gw else None,
            "supported": sum(r["supported"] for r in out),
            "uncorroborated": sum(not r["supported"] for r in out),
            "invented": len(inv),
            "invented_lines": [{"line": r["line"], "why": r["invented_reason"], "edit_rate": r["support"]} for r in inv],
            "uncorroborated_lines": [r["line"] for r in out if not r["supported"] and not r["invented_reason"]][:12]}


# ------------------------------------------------------------------ QC
def qc_col(smp):
    return 0 if smp.get("column") is None else smp["column"]


def tess_raw_col(key, page, col):
    """Raw tesseract text of one column crop of a QC page (from the OCR module's ocr/ output)."""
    f = SCANS / key / "ocr" / f"p{page:04d}.txt"
    if not f.exists():
        return ""
    parts = f.read_text(encoding="utf-8").split("=====COL=====")
    return parts[col] if col < len(parts) else ""


def cer_of(s, key, text, smp):
    """CER of one OCR text against one QC reference, same filter and metric as the tesseract module."""
    stops = O.make_stops(s["foreign"], s.get("stop_exclude", ()))
    rows = O.classify_page(s, text, stops)
    kept = [" ".join(w) for _, w, _ in rows if w]
    ocr_txt = O.norm_cmp(" ".join(kept))
    ref = O.norm_cmp(smp["reference"])
    d = O.approx_substring_dist(ref, ocr_txt)
    return {"ref_chars": len(ref), "edits": d, "cer": round(d / len(ref), 4), "kept_words": len(ocr_txt.split()),
            "ref_words": len(ref.split())}


def qc(keys=None):
    qcs = json.loads(QC_FILE.read_text(encoding="utf-8"))
    tess = O.cer()
    report = {}
    print()
    for key, samples in qcs.items():
        if key not in O.BY_KEY or (keys and key not in keys):
            continue
        s = O.BY_KEY[key]
        stops = O.make_stops(s["foreign"], s.get("stop_exclude", ()))
        pages, groups = [], {}
        for smp in samples:
            col = qc_col(smp)
            print(f"[{key}] p{smp['page']} col {col}", flush=True)
            txt, meta = vlm_page(key, smp["page"], col)
            v = cer_of(s, key, txt, smp)
            tx = tess_raw_col(key, smp["page"], col)
            t = cer_of(s, key, tx, smp) if tx else None
            crops = column_crops(key, smp["page"])
            geom = geometry(crops[col]) if col < len(crops) else (0, 0)
            h = hallucination(txt, smp["reference"] + "\n" + tx, stops, geom, s)
            row = {"page": smp["page"], "column": smp.get("column"), "vlm": v, "tesseract": t, "halluc": h,
                   "secs": meta["secs"], "tiles": meta["tiles"], "looped": meta["looped"],
                   "finish": meta["finish"]}
            pages.append(row)
            g = key if smp.get("column") is None else f"{key}#{smp['column']}"
            groups.setdefault(g, []).append(row)
            print(f"   VLM CER {v['cer']:.3f}  tess CER {t['cer'] if t else None}  lines {h["vlm_lines_total"]}/{h["geom_lines"]} geom "
                  f"words {h['vlm_words']}/{h['geom_words']}  invented {h['invented']}  uncorroborated {h['uncorroborated']}  "
                  f"{meta['secs']}s {meta['tiles']} tiles looped={meta['looped']}", flush=True)
        agg = {}
        for g, rows in groups.items():
            rc = sum(r["vlm"]["ref_chars"] for r in rows)
            ve = sum(r["vlm"]["edits"] for r in rows)
            nl = sum(r["halluc"]["vlm_lines"] for r in rows)
            nt = sum(r["halluc"]["vlm_lines_total"] for r in rows)
            inv = sum(r["halluc"]["invented"] for r in rows)
            unc = sum(r["halluc"]["uncorroborated"] for r in rows)
            gl = sum(r["halluc"]["geom_lines"] for r in rows)
            gw = sum(r["halluc"]["geom_words"] for r in rows)
            vw = sum(r["halluc"]["vlm_words"] for r in rows)
            agg[g] = {"vlm_cer": round(ve / rc, 4), "tesseract_cer": (tess.get(g) or {}).get("cer"),
                      "ref_chars": rc, "vlm_lines": nl, "invented_lines": inv, "invented_rate": round(inv / nl, 4) if nl else None,
                      "uncorroborated_lines": unc, "uncorroborated_rate": round(unc / nl, 4) if nl else None,
                      "geom_lines": gl, "line_ratio": round(nt / gl, 3) if gl else None,
                      "geom_words": gw, "vlm_words": vw, "word_ratio": round(vw / gw, 3) if gw else None,
                      "secs_per_page": round(sum(r["secs"] for r in rows) / len(rows), 1),
                      "looped_calls": sum(r["looped"] for r in rows)}
            a = agg[g]
            a["pass"] = bool(a["vlm_cer"] <= CER_MAX and (a["invented_rate"] or 0) <= INVENTED_MAX)
            print(f"== {g}: VLM CER {a['vlm_cer']:.4f} (tesseract {a['tesseract_cer']}), invented {a['invented_rate']}, "
                  f"uncorroborated {a['uncorroborated_rate']}, line ratio {a['line_ratio']}, word ratio {a['word_ratio']}, "
                  f"{a['secs_per_page']} s/page, PASS={a['pass']}", flush=True)
        report[key] = {"groups": agg, "pages": pages}
    old = json.loads(VLM_QC.read_text(encoding="utf-8")) if VLM_QC.exists() else {}
    old.update(report)
    VLM_QC.write_text(json.dumps(old, indent=1, ensure_ascii=False), encoding="utf-8")
    return old


# ------------------------------------------------------------------ full runs
def target_pages(s):
    """Pages of a source worth sending to the model.  For sources whose pages alternate with translation pages
    the tesseract pass (already done) tells which pages hold the target language; otherwise the whole range."""
    a, b = s["pages"]
    if s.get("lex_cover") or s.get("min_page_words"):
        have = {pg for pg, kept, _ in O.source_lines(s) if kept}
        return sorted(have)
    return list(range(a, b + 1))


def redo_length(key):
    """Pages (column crops) of a source whose raw output hit max_tokens or looped: run again with the retry rule."""
    d = vlm_dir(key)
    bad = sorted({json.loads(f.read_text())["page"] for f in d.glob("p*.json")
                  if "length" in json.loads(f.read_text())["finish"] or json.loads(f.read_text())["looped"]})
    return bad


def run(key, pages=None, limit=None, redo=False):
    s = O.BY_KEY[key]
    cols = [o["col"] if o["col"] is not None else 0 for o in O.outputs(s)]
    if redo:
        pages = redo_length(key)
        for p_ in pages:
            for c_ in cols:
                (vlm_dir(key) / f"p{p_:04d}_c{c_}.json").unlink(missing_ok=True)
    pages = pages or target_pages(s)
    if limit:
        pages = pages[:limit]
    print(f"{key}: {len(pages)} pages x columns {cols} (engine {MODEL})", flush=True)
    t0, done = time.time(), 0
    for i, p in enumerate(pages):
        for c in cols:
            vlm_page(key, p, c)
        done += 1
        if done % 10 == 0 or done == len(pages):
            el = time.time() - t0
            print(f"  {done}/{len(pages)} pages, {el:.0f}s, {el / done:.1f} s/page", flush=True)


# ------------------------------------------------------------------ build
def vlm_source_pages(s, col):
    """(page, kept [(words, col)], dropped lines) for the VLM pages of one output column."""
    d = SCANS / s["key"] / vdir_name(s["key"])
    stops = O.make_stops(s["foreign"], s.get("stop_exclude", ()))
    pages = []
    for f in sorted(d.glob(f"p*_c{col}.txt")):
        pg = int(f.stem[1:5])
        meta = json.loads(f.with_suffix(".json").read_text())
        if not (s["pages"][0] <= pg <= s["pages"][1]):
            continue
        if s.get("split") and col > 0 and meta["ncols"] <= col:
            continue
        if s["key"] in V2 and meta["ncols"] < 2:       # gutter not found on this page: no reliable column crop
            continue
        rows = O.classify_page(s, f.read_text(encoding="utf-8"), stops)
        pages.append((pg, [(w, c) for _, w, c in rows if w], [ln for ln, w, _ in rows if w is None], meta))
    return pages


def vlm_stats(key):
    d = SCANS / key / vdir_name(key)
    metas = [json.loads(f.read_text()) for f in d.glob("p*.json")] if d.exists() else []
    qcp = {x["page"] for x in json.loads(QC_FILE.read_text()).get(key, [])} if QC_FILE.exists() else set()
    full = [m for m in metas if m["page"] not in qcp] or metas
    n = len(metas)
    return {"calls": n, "pages": len({m["page"] for m in metas}), "secs": round(sum(m["secs"] for m in metas), 1),
            "secs_per_col_crop": round(sum(m["secs"] for m in full) / len(full), 1) if full else None}


def grade(c):
    return "none" if c is None else "good" if c <= CER_MAX else "borderline" if c <= 0.08 else "poor"


def grade_label(c):
    """Grade for the manifest: a corpus above the CER gate is labelled 'not certified'."""
    return grade(c) + (", not certified" if c is not None and c > CER_MAX else "")


# Per-source notes written into the manifest and the sources doc (exploratory tier decided by the coordinator).
VLM_NOTES = {
    "popol_vuh_1861": "Exploratory tier, NOT certified: QC CER 5.26 percent is just above the 5 percent gate (tesseract 5.64). "
                      "The hand-transcribed QC reference omits the words smeared by the scan, which Bonsai reads (marking "
                      "unreadable letters with ?), so the QC CER slightly overstates Bonsai's error on the text it kept. "
                      "Use only as an exploratory, clearly labelled tier.",
}


def build():
    CORP.mkdir(parents=True, exist_ok=True)
    qcr = json.loads(VLM_QC.read_text(encoding="utf-8")) if VLM_QC.exists() else {}
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    rows, qc_only = [], []
    for s in O.SOURCES:
        d = SCANS / s["key"] / vdir_name(s["key"])
        if not d.exists() or not list(d.glob("p*_c*.txt")):
            continue
        groups = (qcr.get(s["key"]) or {}).get("groups", {})
        full_run = False
        for o in O.outputs(s):
            col = o["col"] if o["col"] is not None else 0
            g = s["key"] if o["col"] is None else f"{s['key']}#{o['col']}"
            qg = groups.get(g, {})
            qcp = {x["page"] for x in json.loads(QC_FILE.read_text()).get(s["key"], [])}
            pgs = vlm_source_pages(s, col)
            words, pages, dl = [], 0, 0
            for pg, kept, dropped, meta in pgs:
                if not qg.get("pass") and False:
                    continue
                pages += 1
                dl += len(dropped)
                for ws, _ in kept:
                    for w in ws:
                        u = WA.latin_glottal(w)
                        if u:
                            words.append(u)
            n_full = len([1 for pg, *_ in pgs if pg not in qcp])
            if n_full == 0:
                continue                  # only QC pages were run: no corpus
            full_run = True
            words = words[:O.MAX_WORDS]
            if not words:
                continue
            name = o["name"].removesuffix("_ocr") + "_vlm"
            json.dump(words, open(CORP / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
            n = len(words)
            c = qg.get("vlm_cer")
            inv = qg.get("invented_rate")
            size_ok = n >= O.MIN_TOKENS_OK
            cer_ok = c is not None and c <= CER_MAX
            hall_ok = inv is not None and inv <= INVENTED_MAX
            st = vlm_stats(s["key"])
            ocr_name = o["name"]
            manifest[name] = {
                "tokens_available": n, "capped_at": O.MAX_WORDS, "types": len({tuple(w) for w in words}),
                "n_units": len({x for w in words for x in w}), "mean_len": round(sum(map(len, words)) / n, 3),
                "dropped_nonword_tokens": 0, "scheme": "latin_glottal", "text": f"{o['lang']}: {s['edition']}",
                "part": f"VLM re-OCR of scan pages ({pages} pages with the {o['lang']} text)"
                        + (f" (column {o['col']})" if o["col"] is not None else ""),
                "period": "americas", "period_note": s["period"], "attested": s["period"], "traveller": False,
                "family": o["family"], "region": s["region"], "variant_of": ocr_name, "source": f"archive.org/{s['ia']}",
                "source_url": f"https://archive.org/details/{s['ia']}",
                "licence": f"public domain (edition printed {s['year']}; {s['ia_note']})",
                "licence_year": str(s["year"]), "oldest_attested": True, "ocr": True, "ocr_engine": ENGINE,
                "ocr_cer": c, "cer": c, "ocr_cer_threshold": CER_MAX, "ocr_tesseract_cer": qg.get("tesseract_cer"),
                "ocr_invented_rate": inv, "ocr_invented_max": INVENTED_MAX, "ocr_pages": pages,
                "ocr_dropped_european_lines": dl, "ocr_secs_per_col_crop": st["secs_per_col_crop"],
                "ocr_size_ok": size_ok, "ocr_cer_ok": cer_ok, "ocr_hallucination_ok": hall_ok,
                "usable": bool(size_ok and cer_ok and hall_ok), "ocr_grade": grade(c), "grade": grade_label(c),
                "exploratory_tier": bool(size_ok and hall_ok and not cer_ok), "note": VLM_NOTES.get(s["key"]),
                "sample": " ".join("".join(w) for w in words[200:212]),
            }
            rows.append((s, o, name, manifest[name], pages, dl, st))
            print(f"{name:44s} {n:6d} tok  CER {c}  invented {inv}  size_ok={size_ok} cer_ok={cer_ok} "
                  f"hall_ok={hall_ok} usable={manifest[name]['usable']}", flush=True)
        if not full_run:
            qc_only.append(s)
    MANIFEST.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    write_doc(rows, qcr)


def second_attempt_block():
    """Doc block for the second attempt on the two Lima books, from the saved QC json of each stage."""
    def load(n):
        f = O.DATA / n
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    stages = [("1: tesseract column split, plain prompt", load("americas_vlm_qc_attempt1.json")),
              ("2a: per-page gutter split + long-s prompt", load("americas_vlm_qc_attempt2a.json")),
              ("2b: 2a + full-width lines blanked + crop enlarged 1.6x", load("americas_vlm_qc.json"))]
    out = ["### Second attempt on Doctrina 1584 and Lima 1585 (scripts15/world_americas_vlm.py, `V2` sources)", "",
           "Changes: (a) prompt addition 'The book uses the long s (looks like f without the crossbar); transcribe it as s. Expand no "
           "abbreviations; keep tildes as written.'; (b) the tesseract module's fixed column split replaced by a per-page gutter "
           "detector (`gutter_split`: line projection, a tilted cut x = x0 + k*(y - h/2) scored by the number of lines blank on it, "
           "start of the columns below the full-width Spanish block, columns cut row by row along the cut), checked by eye on the "
           "QC pages and on extra pages (Doctrina 40, 70, 100, 150, 55, 120; Lima 60, 130, 250, 100, 200, 400); (c) QC re-run.", "",
           "| source / column | stage | tesseract CER | Bonsai CER | invented rate | pass |", "|---|---|---|---|---|---|"]
    for key in ("doctrina_1584", "tercero_1585"):
        for name, d in stages:
            for g, a in (d.get(key) or {}).get("groups", {}).items():
                out.append(f"| {g} | {name} | {a['tesseract_cer']} | {a['vlm_cer']} | {a['invented_rate']} | {a['pass']} |")
    out += ["", "None of the stages passes the gate (CER <= 5 percent and invented <= 2 percent), so neither book was run in full. "
            "Remaining errors are mostly glyph confusions that no prompt fixes: the long s read as l or f (Quechua 'ruralcan' for "
            "'rurascan', 'Diofana' for 'Diosana'), a dropped h in the ch ligature ('huca' for 'hucha'), and the right-hand words "
            "clipped by the scan. Enlarging the crop 1.6x did not help the Doctrina and let one Lima tile run away "
            "(1,344 lines of '?' on page 130 until max_tokens; the loop detector ignores punctuation-only tokens, so the client "
            "does not catch it); the script now filters such lines and retries a tile that hits max_tokens once with presence "
            "penalty 1.5.", ""]
    return out


def write_doc(rows, qcr):
    sec = [MARK_B, "", "## Scanned old editions, vision-model re-OCR (scripts15/world_americas_vlm.py)", "",
           f"The same page crops as the tesseract section above, read by the local vision model {ENGINE} "
           "(local model server only, temperature 0.1, top_p 0.8, top_k 20, presence penalty 0, prompt: transcribe "
           "exactly, original orthography, line by line, `?` for unreadable). The European-language line filter, the "
           "CER method and the corpus format are the tesseract module's, so the numbers are comparable. A VLM can "
           "invent plausible text, so each source also has an invented-content rate (lines that no witness supports AND "
           "are fluent European text, duplicates, or beyond the page's line count; see the script docstring). A source "
           f"is run in full only when CER <= {int(CER_MAX * 100)} percent and invented rate <= {int(INVENTED_MAX * 100)} percent. "
           "Raw VLM text in `data15/raw/americas_scans/<key>/vlm/` (gitignored), QC detail in "
           "`data15/americas_vlm_qc.json`.", "",
           "| source / column | tesseract CER | Bonsai CER | invented rate | uncorroborated rate | line ratio | s/page | full run |",
           "|---|---|---|---|---|---|---|---|"]
    ran = {n: (pages, st) for _, _, n, _, pages, _, st in rows}
    for key, v in qcr.items():
        for g, a in v["groups"].items():
            nm = [o["name"].removesuffix("_ocr") + "_vlm" for o in O.outputs(O.BY_KEY[key])
                  if g in (key, f"{key}#{o['col']}")]
            r = ran.get(nm[0]) if nm else None
            sec.append(f"| {g} | {a['tesseract_cer']} | {a['vlm_cer']} | {a['invented_rate']} | {a['uncorroborated_rate']} | "
                       f"{a['line_ratio']} | {a['secs_per_page']} | {('%d pages' % r[0]) if r else ('no (' + ('failed gate' if not a['pass'] else 'pending') + ')')} |")
    sec.append("")
    sec += second_attempt_block()
    for s, o, name, m, pages, dl, st in rows:
        sec += [f"### {name}", "",
                f"- **Text / edition:** {s['edition']} ({s['year']})",
                f"- **Source URL:** {m['source_url']}  (PDF `{s['ia']}.pdf`)",
                f"- **Licence status:** {m['licence']}",
                f"- **OCR engine:** {ENGINE}; tesseract version of the same text: `{m['variant_of']}`",
                f"- **Pages run:** {pages} ({st['secs_per_col_crop']} s per column crop, {st['secs']} s total for this source)",
                f"- **Language kept:** {o['lang']}" + (f" (column {o['col']})" if o["col"] is not None else ""),
                f"- **Tokens:** {m['tokens_available']} ({m['types']} types); QC CER {m['ocr_cer']} (tesseract "
                f"{m['ocr_tesseract_cer']}); invented rate {m['ocr_invented_rate']}; size >= {O.MIN_TOKENS_OK}: "
                f"{m['ocr_size_ok']}; grade {m['grade']}; **usable: {m['usable']}**"
                + ("; **exploratory tier**" if m.get("exploratory_tier") else "")]
        if m.get("note"):
            sec.append(f"- **Note:** {m['note']}")
        sec.append("")
    sec.append(MARK_E)
    block = "\n".join(sec) + "\n"
    doc = SOURCES_DOC.read_text(encoding="utf-8")
    if MARK_B in doc and MARK_E in doc:
        a, b = doc.index(MARK_B), doc.index(MARK_E) + len(MARK_E)
        doc = doc[:a] + block.rstrip("\n") + doc[b:]
    elif O.MARK_E in doc:
        i = doc.index(O.MARK_E) + len(O.MARK_E)
        doc = doc[:i] + "\n\n" + block.rstrip("\n") + doc[i:]
    else:
        doc = doc.rstrip("\n") + "\n\n" + block
    SOURCES_DOC.write_text(doc, encoding="utf-8")


def status():
    for s in O.SOURCES:
        st = vlm_stats(s["key"])
        if st["calls"]:
            print(s["key"], st)


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "qc":
        qc(argv[2:] or None)
    elif cmd == "run":
        pages, limit, rest = None, None, argv[3:]
        if "--pages" in rest:
            pages = [int(x) for x in rest[rest.index("--pages") + 1].split(",")]
        if "--limit" in rest:
            limit = int(rest[rest.index("--limit") + 1])
        run(argv[2], pages, limit, "--redo-length" in rest)
    elif cmd == "build":
        build()
    elif cmd == "status":
        status()
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
