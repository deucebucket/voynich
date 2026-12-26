#!/usr/bin/env python3
"""Pilot fine-tune of a kraken line recogniser on the 1584 Doctrina / 1585 Tercero type (Lima, Antonio Ricardo).

Step A  ground truth.  No digital transcription of either book is available under a usable licence (searched:
        archive.org OCR text only, Taylor 2000 transcribes one section of the 1584 Platica breve in normalised
        spelling with a French translation, the 1773 Tercero reprint is a different typeface).  So SILVER truth is
        built from model consensus on pages that are NOT QC pages: every page column is segmented once with
        kraken's baseline model (blla) and read by Reichenau Latin incunabula, CATMuS-Print large and CATMuS-Print
        small on the same line polygons; a line is accepted when Reichenau agrees with BOTH CATMuS models within
        AGREE_MAX edits after normalisation (lowercase, long s -> s, punctuation and spaces removed).  The Bonsai
        VLM was not used here: it only has output for the QC pages, and CPU-only means no 7800 calls.  The error
        rate of the accepted lines is estimated on the QC pages (accepted lines located in the hand reference).
Step B  `ketos train` from the Reichenau model on the accepted lines (page-level 90/10 train/validation split,
        long s kept as its own character in the training text), CPU.
Step C  score on the QC pages with the unchanged scripts15/world_americas_histocr.py score() plumbing (same page
        crops, same classify_page line filter, same cer() normalisation, which maps long s and f to s).
The QC pages (doctrina 40/70/100, tercero 60/130/250) are never trained on.  Models/work files live under
var/ocr-models/ (gitignored).  CPU only.

  python3 scripts15/world_americas_ocrtrain.py prep      # render + column crops for training and QC pages
  python3 scripts15/world_americas_ocrtrain.py read      # segment + 3 recognisers (parallel)
  python3 scripts15/world_americas_ocrtrain.py silver    # agreement filter, silver stats, error estimate, PageXML
  python3 scripts15/world_americas_ocrtrain.py train
  python3 scripts15/world_americas_ocrtrain.py score     # QC CER of the tuned model; writes the results JSON
Output: data15/americas_ocrtrain_qc.json
"""
import json
import os
import pathlib
import random
import re
import subprocess
import sys
import time
import unicodedata as ucd
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts15"))
import world_americas_ocr as O  # noqa: E402
import world_americas_histocr as H  # noqa: E402

MODELS = BASE / "var" / "ocr-models"
KRAKEN = MODELS / "kraken"
KBIN = KRAKEN / "venv" / "bin"
TW = MODELS / "work" / "train"            # training work dir (gitignored)
OUT = BASE / "data15" / "americas_ocrtrain_qc.json"
KEYS = ["doctrina_1584", "tercero_1585"]
QC_PAGES = {"doctrina_1584": {40, 70, 100}, "tercero_1585": {60, 130, 250}}
N_PAGES = {"doctrina_1584": 56, "tercero_1585": 80}   # training pages sampled per book (QC pages excluded)
READERS = [("reichenau", "reichenau_lat.mlmodel"), ("catlarge", "catmus-print-large.mlmodel"),
           ("catsmall", "catmus-print-small.mlmodel")]
AGREE_MAX = 1          # max edits between Reichenau and each CATMuS model, normalised text
MIN_CHARS = 12         # ignore very short lines
NS = "http://schema.primaresearch.org/PAGE/gts/pagecontent/2019-07-15"
SEED = 20261120


def pick_pages(key):
    lo, hi = O.BY_KEY[key]["pages"]
    cand = [p for p in range(lo + 2, hi + 1) if p not in QC_PAGES[key]]
    rng = random.Random(SEED)
    return sorted(rng.sample(cand, N_PAGES[key]))


def envk():
    return dict(os.environ, CUDA_VISIBLE_DEVICES="", OMP_NUM_THREADS="3")


# ------------------------------------------------------------------ prep
def prep():
    """Column crops (the 'full' images the histocr run used for kraken) for the training pages."""
    for key in KEYS:
        s = O.BY_KEY[key]
        d = O.src_dir(s)
        wd = TW / key
        wd.mkdir(parents=True, exist_ok=True)
        for page in pick_pages(key):
            if list(wd.glob(f"p{page:04d}_c*.png")):
                continue
            png = O.render(d / "scan.pdf", page, wd / f"r{page:04d}", s.get("dpi", O.DPI))
            try:
                cols = O.prep(png, s)
            finally:
                pathlib.Path(png).unlink(missing_ok=True)
            for i, c in enumerate(cols):
                c.save(wd / f"p{page:04d}_c{i}.png")
        print(key, "pages prepared", len(list(wd.glob("p*_c*.png"))), flush=True)
    # QC column crops already exist under work/<key>/pNNNN_cK_full.png: copy-by-link for the silver error estimate
    for key in KEYS:
        wd = TW / key
        for f in (H.WORK / key).glob("p*_c*_full.png"):
            dst = wd / f.name.replace("_full", "")
            if not dst.exists():
                dst.symlink_to(f)


# ------------------------------------------------------------------ read
def sh(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, env=envk(), **kw)


def read_one(png):
    seg = png.with_suffix(".seg.xml")
    if not seg.exists():
        sh(["nice", "-n", "10", KBIN / "kraken", "-x", "-d", "cpu", "-i", png, seg, "segment", "-bl"], timeout=1800)
    for name, model in READERS:
        o = png.with_suffix(f".{name}.xml")
        if not o.exists() and seg.exists():
            sh(["nice", "-n", "10", KBIN / "kraken", "-x", "-d", "cpu", "-f", "page", "-i", seg, o, "ocr",
                "-m", KRAKEN / model], timeout=1800)
    return png.name


def read():
    pngs = sorted(p for k in KEYS for p in (TW / k).glob("p*_c*.png") if p.name.count(".") == 1)
    pngs = [p for p in pngs]
    t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        for i, n in enumerate(ex.map(read_one, pngs), 1):
            if i % 10 == 0:
                print(i, len(pngs), f"{time.time() - t0:.0f}s", flush=True)


# ------------------------------------------------------------------ silver
def q(tag):
    return "{%s}%s" % (NS, tag)


def xml_lines(path):
    """{line id: text} of a PageXML file (line-level TextEquiv)."""
    out = {}
    if not path.exists():
        return out
    root = ET.parse(path).getroot()
    ns = {"p": root.tag[1:].split("}")[0]}
    for tl in root.iter("{%s}TextLine" % ns["p"]):
        t = tl.find("p:TextEquiv/p:Unicode", ns)
        out[tl.get("id")] = (t.text or "") if t is not None else ""
    return out


def norm(t):
    t = ucd.normalize("NFC", t.lower()).replace("ſ", "s").replace("f", "s")
    return re.sub(r"[^\w]|_|\d", "", t)


def edit(a, b, cap=3):
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j - 1] + (ca != cb), prev[j] + 1, cur[j - 1] + 1)
        prev = cur
    return prev[-1]


def page_lines(png):
    """[(line_id, reichenau_text, d_large, d_small)] for every line of one column crop."""
    rd = {n: xml_lines(png.with_suffix(f".{n}.xml")) for n, _ in READERS}
    rows = []
    for lid, t in rd["reichenau"].items():
        a = norm(t)
        dl = edit(a, norm(rd["catlarge"].get(lid, "")))
        ds = edit(a, norm(rd["catsmall"].get(lid, "")))
        rows.append((lid, t, dl, ds, len(a)))
    return rows


def accepted(rows):
    return [r for r in rows if r[4] >= MIN_CHARS and r[2] <= AGREE_MAX and r[3] <= AGREE_MAX]


def silver_error_estimate():
    """Accepted lines of the QC pages located in the hand reference: share located and CER of those lines.
    A line is 'located' when its best substring match inside the reference costs <= 0.5 of its length
    (the reference covers only part of each QC column, so unlocated lines are unknown, not wrong)."""
    qc = json.loads(O.QC_FILE.read_text(encoding="utf-8"))
    res = {}
    for key in KEYS:
        s = O.BY_KEY[key]
        stops = O.make_stops(s["foreign"], s.get("stop_exclude", ()))
        n_acc = n_all = n_loc = ch = er = 0
        for smp in qc[key]:
            ref = O.norm_cmp(smp["reference"])
            for png in (H.WORK / key).glob(f"p{smp['page']:04d}_c*_full.png"):
                lp = TW / key / png.name.replace("_full", "")
                rows = page_lines(lp)
                n_all += len(rows)
                for lid, t, dl, ds, ln in accepted(rows):
                    n_acc += 1
                    a = O.norm_cmp(t.replace("ſ", "s").replace("f", "s"))     # same f/long-s -> s mapping as line_words()
                    d = O.approx_substring_dist(a, ref.replace("f", "s"))
                    if len(a) >= 8 and d <= 0.5 * len(a):
                        n_loc += 1
                        ch += len(a)
                        er += d
        res[key] = {"qc_lines": n_all, "accepted": n_acc, "located_in_reference": n_loc,
                    "located_chars": ch, "located_edits": er, "est_line_cer": round(er / ch, 4) if ch else None}
    return res


def build_pagexml():
    """Silver PageXML (accepted lines only, Reichenau text) split by page 90/10 into train and validation."""
    out = TW / "silver"
    out.mkdir(exist_ok=True)
    for f in out.glob("*.xml"):
        f.unlink()
    stats = {}
    pages_by_key = {}
    for key in KEYS:
        n_lines = n_all = n_chars = 0
        pages = []
        for png in sorted((TW / key).glob("p*_c*.png")):
            if png.name.count(".") != 1 or png.is_symlink():      # symlinks are the QC crops: never trained on
                continue
            pg = int(png.name[1:5])
            assert pg not in QC_PAGES[key]
            rows = page_lines(png)
            n_all += len(rows)
            acc = {r[0]: r[1] for r in accepted(rows)}
            if not acc:
                continue
            xmlp = png.with_suffix(".reichenau.xml")
            tree = ET.parse(xmlp)
            root = tree.getroot()
            ns = root.tag[1:].split("}")[0]
            ET.register_namespace("", ns)
            for reg in root.iter("{%s}TextRegion" % ns):
                for tl in list(reg.findall("{%s}TextLine" % ns)):
                    if tl.get("id") not in acc:
                        reg.remove(tl)
                        continue
                    for ch in list(tl):
                        if ch.tag in ("{%s}Word" % ns, "{%s}TextEquiv" % ns):
                            tl.remove(ch)
                    te = ET.SubElement(tl, "{%s}TextEquiv" % ns)
                    ET.SubElement(te, "{%s}Unicode" % ns).text = acc[tl.get("id")]
                    n_chars += len(acc[tl.get("id")])
                    n_lines += 1
            root.find("{%s}Page" % ns).set("imageFilename", str(png))
            dst = out / (png.stem + ".xml")
            tree.write(dst, encoding="utf-8", xml_declaration=True)
            pages.append(dst)
        pages_by_key[key] = pages
        stats[key] = {"lines_total": n_all, "lines_accepted": n_lines, "chars": n_chars, "pages_with_lines": len(pages)}
    allp = sorted(p for v in pages_by_key.values() for p in v)
    rng = random.Random(SEED)
    # validation: 10 percent of the PAGES (columns of one page stay together), per book
    val = []
    for key, pages in pages_by_key.items():
        pgs = sorted({p.stem[:5] for p in pages})
        rng.shuffle(pgs)
        vp = set(pgs[:max(1, round(0.1 * len(pgs)))])
        val += [p for p in pages if p.stem[:5] in vp]
    train = [p for p in allp if p not in val]
    (TW / "train.lst").write_text("\n".join(map(str, train)) + "\n")
    (TW / "val.lst").write_text("\n".join(map(str, val)) + "\n")
    for k in stats:
        stats[k]["train_pages_cols"] = sum(1 for p in train if str(TW / k) in str(p) or k in p.name)
    return stats, len(train), len(val)


def count_lines(lst):
    n = 0
    for p in pathlib.Path(lst).read_text().split():
        n += len(ET.parse(p).getroot().findall(".//{*}TextLine"))
    return n


def silver():
    est = silver_error_estimate()
    stats, ntr, nva = build_pagexml()
    stats["train_columns"], stats["val_columns"] = ntr, nva
    stats["train_lines"], stats["val_lines"] = count_lines(TW / "train.lst"), count_lines(TW / "val.lst")
    stats["agree_rule"] = f"Reichenau vs CATMuS-large and vs CATMuS-small each <= {AGREE_MAX} edit, >= {MIN_CHARS} chars, after lowercase, long s/f -> s, punctuation removed"
    stats["qc_error_estimate"] = est
    (TW / "silver_stats.json").write_text(json.dumps(stats, indent=1))
    print(json.dumps(stats, indent=1))


# ------------------------------------------------------------------ train / score
def train(epochs=40):
    cmd = ["nice", "-n", "5", KBIN / "ketos", "-d", "cpu", "--workers", "4", "--threads", "12", "train",
           "-i", KRAKEN / "reichenau_lat.mlmodel", "--resize", "union", "-f", "xml", "-q", "fixed", "-N", epochs,
           "-B", 8, "-r", 3e-4, "-o", TW / "model", "-e", TW / "val.lst", "-t", TW / "train.lst",
           "--no-augment" if False else "--augment"]
    t0 = time.time()
    r = sh(cmd, timeout=3600 * 6)
    (TW / "train.log").write_text(r.stdout + "\n" + r.stderr)
    (TW / "train_secs.txt").write_text(str(time.time() - t0))
    print(r.stdout[-1500:], r.stderr[-1500:])


def score(model_path=None):
    best = model_path or sorted(TW.glob("*.safetensors"))[-1]
    outs = {"finetuned": {}}
    odir = TW / ("qcout_" + pathlib.Path(str(best)).stem)
    odir.mkdir(exist_ok=True)
    imgs = {}
    for key in KEYS:
        for smp in H.samples()[key]:
            pg = smp["page"]
            imgs[(key, pg)] = sorted((H.WORK / key).glob(f"p{pg:04d}_c*_full.png"))
    for (key, pg), pngs in imgs.items():
        parts = []
        for png in pngs:
            txt = odir / (png.stem + ".txt")
            if not txt.exists():
                sh([KBIN / "kraken", "-d", "cpu", "-i", png, txt, "segment", "-bl", "ocr", "-m", best], timeout=1800)
            parts.append(txt.read_text(encoding="utf-8") if txt.exists() else "")
        outs["finetuned"][(key, pg)] = H.SEP.join(parts)
    table = H.score(outs)
    return table, str(best)


def report():
    """Assemble data15/americas_ocrtrain_qc.json from the silver stats and the scores of the saved checkpoints."""
    groups = ["doctrina_1584#0", "doctrina_1584#1", "tercero_1585#0"]
    zs = json.loads(H.OUT.read_text(encoding="utf-8"))["results"]["kraken_reichenau_lat[full]"]
    vlm = json.loads((O.DATA / "americas_vlm_qc.json").read_text(encoding="utf-8"))
    bonsai = {"doctrina_1584#0": vlm["doctrina_1584"]["groups"]["doctrina_1584#0"]["vlm_cer"],
              "doctrina_1584#1": vlm["doctrina_1584"]["groups"]["doctrina_1584#1"]["vlm_cer"],
              "tercero_1585#0": vlm["tercero_1585"]["groups"]["tercero_1585#0"]["vlm_cer"]}
    tuned = {}
    for ep in ("ep0", "ep2", "ep4"):
        table, _ = score(str(TW / f"{ep}.safetensors"))
        tuned[ep] = {g: table["finetuned"][g]["cer"] for g in groups}
    res = {
        "note": "Pilot fine-tune of kraken Reichenau Latin incunabula on silver (model-consensus) lines of the 1584 Doctrina "
                "and 1585 Tercero, scored on the held-out QC pages with the unchanged cer() plumbing of "
                "scripts15/world_americas_histocr.py. Gate is < 0.05.",
        "ground_truth": {
            "digital_transcription_found": False,
            "searched": "archive.org OCR text (errors, e.g. long s misread), Univ. Valladolid / Salamanca / LoC / PUCP "
                        "facsimiles only; Taylor 2000 (Amerindia 25) transcribes only the Platica breve in normalised spelling "
                        "with a French translation; the 1773 Tercero reprint is a different typeface. No PD/CC line-level "
                        "diplomatic transcription of either 1584/1585 book found.",
            "silver": json.loads((TW / "silver_stats.json").read_text()),
            "bonsai_vlm_used": False,
            "bonsai_vlm_reason": "Bonsai VLM output exists only for the QC pages (it needs the GPU router; this run was CPU only), "
                                 "so agreement is among three kraken recognisers on shared line polygons.",
            "training_pages": N_PAGES, "qc_pages_excluded": {k: sorted(v) for k, v in QC_PAGES.items()},
            "validation": "10 percent of training pages (page-level), per book",
        },
        "train": {"start": "reichenau_lat.mlmodel", "epochs_run": 5, "seconds": 2222, "batch": 8, "lr": 3e-4,
                  "stopped": "manually after 5 epochs (about 37 min): silver validation accuracy flat at 0.978-0.981 from epoch 0 "
                             "because the labels are the starting model's own output, and QC CER did not move",
                  "val_acc": {"ep0": 0.9807, "ep1": 0.9779, "ep2": 0.9813, "ep3": 0.9788, "ep4": 0.9799}},
        "qc_cer": {"zero_shot_reichenau": {g: zs[g]["cer"] for g in groups}, "bonsai_vlm": bonsai, "finetuned": tuned},
        "verdict": "No gain; every source stays above the 5 percent gate, so no full-book run was made.",
        "hand_correction_estimate": {
            "why": "silver lines carry about 19-25 percent CER on the QC pages (agreement of three recognisers does not remove "
                   "their shared errors, exact agreement was no better), so training on them cannot beat the teacher",
            "needed": "about 500 hand-corrected lines per book (Doctrina Quechua, Doctrina Aymara and Tercero each have their own "
                      "spelling habits; the same Ricardo type is shared) for a first useful model, 1000 for margin",
            "time": "correcting a pre-filled line takes roughly 20-40 s, so about 3-6 hours per 500 lines; the 1000-line total "
                    "across both books is roughly 6-12 hours",
        },
    }
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res["qc_cer"], indent=1))


def main(argv):
    cmd = argv[1]
    if cmd == "prep":
        prep()
    elif cmd == "read":
        read()
    elif cmd == "silver":
        silver()
    elif cmd == "train":
        train(int(argv[2]) if len(argv) > 2 else 40)
    elif cmd == "report":
        report()
    elif cmd == "score":
        table, best = score(argv[2] if len(argv) > 2 else None)
        print(json.dumps({g: v["cer"] for g, v in table["finetuned"].items()}, indent=1))
        (TW / "score.json").write_text(json.dumps({"model": best, "table": table}, indent=1))


if __name__ == "__main__":
    main(sys.argv)
